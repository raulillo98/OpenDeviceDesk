from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


TOOL_NAMES = (
    "idevice_id",
    "ideviceinfo",
    "idevicebackup2",
    "ideviceinstaller",
    "idevicediagnostics",
)


@dataclass(frozen=True)
class Device:
    udid: str
    name: str = "Dispositivo Apple"
    product_type: str = "Desconocido"
    product_version: str = "Desconocida"
    serial_number: str = "Desconocido"

    @property
    def label(self) -> str:
        return f"{self.name} · {self.product_type} · iOS {self.product_version}"


@dataclass(frozen=True)
class CommandResult:
    command: str
    returncode: int
    output: str


class DeviceTools:
    """Runs the user's local libimobiledevice utilities without a shell."""

    def __init__(self, extra_directory: str | None = None):
        self.extra_directory = extra_directory or ""

    def set_directory(self, directory: str) -> None:
        self.extra_directory = directory

    def find_tool(self, name: str) -> str | None:
        suffix = ".exe" if os.name == "nt" else ""
        filename = f"{name}{suffix}"
        if self.extra_directory:
            candidate = Path(self.extra_directory) / filename
            if candidate.is_file():
                return str(candidate)
        return shutil.which(filename) or shutil.which(name)

    def missing_tools(self) -> list[str]:
        return [name for name in TOOL_NAMES if self.find_tool(name) is None]

    def _run(
        self,
        tool: str,
        args: list[str],
        *,
        udid: str | None = None,
        timeout: int | None = None,
    ) -> CommandResult:
        executable = self.find_tool(tool)
        if executable is None:
            raise FileNotFoundError(f"No se encontró {tool}.exe. Selecciona la carpeta de herramientas.")
        command = [executable]
        if udid:
            command.extend(["-u", udid])
        command.extend(args)
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        output = "\n".join(part for part in (completed.stdout.strip(), completed.stderr.strip()) if part)
        return CommandResult(Path(executable).name, completed.returncode, output)

    def _read_key(self, udid: str, key: str) -> str:
        result = self._run("ideviceinfo", ["-k", key], udid=udid, timeout=30)
        if result.returncode != 0:
            return "Desconocido"
        return result.output.strip() or "Desconocido"

    def discover(self) -> list[Device]:
        result = self._run("idevice_id", ["-l"], timeout=30)
        if result.returncode != 0:
            raise RuntimeError(result.output or "No se pudo consultar la lista de dispositivos.")
        devices: list[Device] = []
        for udid in result.output.splitlines():
            udid = udid.strip()
            if not udid:
                continue
            devices.append(
                Device(
                    udid=udid,
                    name=self._read_key(udid, "DeviceName"),
                    product_type=self._read_key(udid, "ProductType"),
                    product_version=self._read_key(udid, "ProductVersion"),
                    serial_number=self._read_key(udid, "SerialNumber"),
                )
            )
        return devices

    def export_info(self, device: Device) -> dict[str, str]:
        result = self._run("ideviceinfo", [], udid=device.udid, timeout=30)
        if result.returncode != 0:
            raise RuntimeError(result.output or "No se pudo leer la información del dispositivo.")
        info: dict[str, str] = {}
        for line in result.output.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                info[key.strip()] = value.strip()
        return info

    def backup(self, device: Device, directory: str, log: Callable[[str], None]) -> CommandResult:
        return self._run("idevicebackup2", ["backup", "--full", directory], udid=device.udid)

    def restore(self, device: Device, directory: str, log: Callable[[str], None]) -> CommandResult:
        return self._run("idevicebackup2", ["restore", directory], udid=device.udid)

    def install_ipa(self, device: Device, ipa_path: str, log: Callable[[str], None]) -> CommandResult:
        return self._run("ideviceinstaller", ["install", ipa_path], udid=device.udid)

    def restart(self, device: Device, log: Callable[[str], None]) -> CommandResult:
        return self._run("idevicediagnostics", ["restart"], udid=device.udid, timeout=60)

    @staticmethod
    def save_info(path: str, device: Device, info: dict[str, str]) -> None:
        payload = {
            "device": {
                "name": device.name,
                "model": device.product_type,
                "system_version": device.product_version,
                "serial_number": device.serial_number,
                "udid": device.udid,
            },
            "details": info,
        }
        Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
