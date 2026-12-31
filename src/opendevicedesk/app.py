from __future__ import annotations

import json
import os
import queue
import threading
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from typing import Callable

from . import __version__
from .device_tools import CommandResult, Device, DeviceTools, TOOL_NAMES


BG = "#0b1020"
PANEL = "#121a2d"
PANEL_2 = "#182238"
TEXT = "#f3f6ff"
MUTED = "#a9b5cb"
ACCENT = "#69d2b2"
LINE = "#27344f"


def settings_path() -> Path:
    base = Path(os.environ.get("APPDATA", Path.home())) / "OpenDeviceDesk"
    base.mkdir(parents=True, exist_ok=True)
    return base / "settings.json"


class OpenDeviceDesk:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("OpenDeviceDesk")
        self.root.geometry("1080x760")
        self.root.minsize(890, 650)
        self.root.configure(bg=BG)
        self.events: queue.Queue[tuple[str, object]] = queue.Queue()
        self.devices: list[Device] = []
        self.selected_device: Device | None = None
        self.busy = False
        self.settings = self._load_settings()
        self.tools = DeviceTools(self.settings.get("tools_directory", ""))
        self._configure_theme()
        self._build_ui()
        self._refresh_dependencies()
        self.root.after(120, self._drain_events)

    def _load_settings(self) -> dict[str, str]:
        try:
            return json.loads(settings_path().read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def _save_settings(self) -> None:
        self.settings["tools_directory"] = self.tools.extra_directory
        settings_path().write_text(json.dumps(self.settings, indent=2), encoding="utf-8")

    def _configure_theme(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=PANEL)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=("Segoe UI", 9))
        style.configure("Card.TLabel", background=PANEL, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("CardMuted.TLabel", background=PANEL, foreground=MUTED, font=("Segoe UI", 9))
        style.configure("Title.TLabel", background=BG, foreground=TEXT, font=("Segoe UI Semibold", 24))
        style.configure("Section.TLabel", background=PANEL, foreground=TEXT, font=("Segoe UI Semibold", 12))
        style.configure("TButton", padding=(13, 9), font=("Segoe UI Semibold", 9), background=PANEL_2, foreground=TEXT, borderwidth=0)
        style.map("TButton", background=[("active", "#253653"), ("disabled", "#202b40")], foreground=[("disabled", "#64718a")])
        style.configure("Accent.TButton", padding=(13, 9), font=("Segoe UI Semibold", 9), background=ACCENT, foreground="#071b18", borderwidth=0)
        style.map("Accent.TButton", background=[("active", "#8ae1c9"), ("disabled", "#42555b")], foreground=[("disabled", "#7d9291")])
        style.configure("TCombobox", fieldbackground=PANEL_2, background=PANEL_2, foreground=TEXT, arrowcolor=TEXT, padding=8)
        style.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor=PANEL_2, bordercolor=PANEL_2, lightcolor=ACCENT, darkcolor=ACCENT)

    def _build_ui(self) -> None:
        shell = ttk.Frame(self.root, padding=(30, 24))
        shell.pack(fill="both", expand=True)

        top = ttk.Frame(shell)
        top.pack(fill="x")
        brand = ttk.Frame(top)
        brand.pack(side="left", fill="x", expand=True)
        ttk.Label(brand, text="OpenDeviceDesk", style="Title.TLabel").pack(anchor="w")
        ttk.Label(brand, text="Herramientas abiertas para gestionar tus dispositivos Apple", style="Muted.TLabel").pack(anchor="w", pady=(2, 0))
        ttk.Label(top, text=f"VERSIÓN {__version__}", style="Muted.TLabel").pack(side="right", anchor="n", pady=12)

        self.notice = tk.Label(
            shell,
            text="",
            anchor="w",
            justify="left",
            padx=14,
            pady=11,
            bg="#332b1a",
            fg="#ffe4a3",
            font=("Segoe UI", 9),
            wraplength=960,
        )
        self.notice.pack(fill="x", pady=(20, 18))

        columns = ttk.Frame(shell)
        columns.pack(fill="both", expand=True)
        left = ttk.Frame(columns, style="Card.TFrame", padding=20)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right = ttk.Frame(columns, style="Card.TFrame", padding=20)
        right.pack(side="left", fill="both", expand=True, padx=(10, 0))

        ttk.Label(left, text="Dispositivo", style="Section.TLabel").pack(anchor="w")
        ttk.Label(left, text="Conecta por USB, desbloquea el dispositivo y acepta la solicitud de confianza.", style="CardMuted.TLabel", wraplength=420).pack(anchor="w", pady=(7, 14))
        picker_row = ttk.Frame(left, style="Card.TFrame")
        picker_row.pack(fill="x")
        self.device_var = tk.StringVar(value="Ningún dispositivo conectado")
        self.device_combo = ttk.Combobox(picker_row, textvariable=self.device_var, state="readonly", width=37)
        self.device_combo.pack(side="left", fill="x", expand=True)
        self.device_combo.bind("<<ComboboxSelected>>", self._on_select_device)
        ttk.Button(picker_row, text="Buscar", style="Accent.TButton", command=self.discover).pack(side="left", padx=(8, 0))

        self.device_details = tk.Label(left, text="Conecta un iPhone o iPad para ver su información.", bg=PANEL, fg=MUTED, justify="left", anchor="nw", font=("Segoe UI", 9), wraplength=440)
        self.device_details.pack(fill="x", pady=(16, 20))

        ttk.Label(left, text="Acciones", style="Section.TLabel").pack(anchor="w", pady=(0, 12))
        actions = ttk.Frame(left, style="Card.TFrame")
        actions.pack(fill="x")
        action_items = [
            ("Crear respaldo", self.create_backup),
            ("Restaurar respaldo", self.restore_backup),
            ("Instalar archivo IPA", self.install_ipa),
            ("Reiniciar dispositivo", self.restart_device),
            ("Exportar información JSON", self.export_info),
            ("Supervisar (requiere Mac)", self.open_supervision_guide),
        ]
        for index, (label, command) in enumerate(action_items):
            row, col = divmod(index, 2)
            button = ttk.Button(actions, text=label, command=command)
            button.grid(row=row, column=col, sticky="ew", padx=(0 if col == 0 else 6, 6 if col == 0 else 0), pady=5)
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)

        ttk.Label(right, text="Actividad", style="Section.TLabel").pack(anchor="w")
        ttk.Label(right, text="El resultado de cada acción aparecerá aquí.", style="CardMuted.TLabel").pack(anchor="w", pady=(7, 12))
        self.progress = ttk.Progressbar(right, mode="indeterminate")
        self.progress.pack(fill="x", pady=(0, 12))
        self.log = tk.Text(right, height=20, bg="#0c1323", fg="#d8e2f5", insertbackground=TEXT, relief="flat", padx=12, pady=10, wrap="word", font=("Cascadia Mono", 9), state="disabled")
        self.log.pack(fill="both", expand=True)

        footer = ttk.Frame(shell)
        footer.pack(fill="x", pady=(16, 0))
        self.tools_status = ttk.Label(footer, text="", style="Muted.TLabel")
        self.tools_status.pack(side="left", fill="x", expand=True)
        ttk.Button(footer, text="Elegir carpeta de herramientas…", command=self.choose_tools_directory).pack(side="right")

    def _refresh_dependencies(self) -> None:
        missing = self.tools.missing_tools()
        if missing:
            self.notice.configure(text="Faltan herramientas de libimobiledevice: " + ", ".join(name + ".exe" for name in missing) + ". Instálalas y selecciona su carpeta en la parte inferior.")
            self.tools_status.configure(text=f"Faltan {len(missing)} de {len(TOOL_NAMES)} herramientas")
        else:
            self.notice.configure(text="Herramientas listas. Para conexión USB en Windows también se necesita Apple Devices o iTunes.", bg="#16342d", fg="#b8f5de")
            location = self.tools.extra_directory or "PATH"
            self.tools_status.configure(text=f"Herramientas listas · {location}")

    def choose_tools_directory(self) -> None:
        directory = filedialog.askdirectory(title="Selecciona la carpeta que contiene las herramientas de libimobiledevice")
        if directory:
            self.tools.set_directory(directory)
            self._save_settings()
            self._refresh_dependencies()
            self._append_log(f"Carpeta seleccionada: {directory}")

    def _on_select_device(self, _event: object = None) -> None:
        index = self.device_combo.current()
        self.selected_device = self.devices[index] if 0 <= index < len(self.devices) else None
        if self.selected_device:
            device = self.selected_device
            self.device_details.configure(text=f"Nombre: {device.name}\nModelo: {device.product_type}\niOS/iPadOS: {device.product_version}\nSerie: {device.serial_number}\nUDID: {device.udid}", fg=TEXT)

    def _append_log(self, text: str) -> None:
        self.log.configure(state="normal")
        self.log.insert("end", text.rstrip() + "\n\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _start_job(self, label: str, work: Callable[[], object]) -> None:
        if self.busy:
            return
        self.busy = True
        self.progress.start(12)
        self._append_log(label)

        def run() -> None:
            try:
                result = work()
                self.events.put(("success", (label, result)))
            except Exception as exc:  # surfaced in the activity panel for the user
                self.events.put(("error", (label, str(exc))))

        threading.Thread(target=run, daemon=True).start()

    def _drain_events(self) -> None:
        try:
            while True:
                kind, payload = self.events.get_nowait()
                self.busy = False
                self.progress.stop()
                if kind == "success":
                    label, result = payload  # type: ignore[misc]
                    if isinstance(result, list) and (not result or isinstance(result[0], Device)):
                        self.devices = result
                        self.device_combo["values"] = [device.label for device in self.devices]
                        if self.devices:
                            self.device_combo.current(0)
                            self._on_select_device()
                            self._append_log(f"{len(self.devices)} dispositivo(s) encontrado(s).")
                        else:
                            self.selected_device = None
                            self.device_var.set("Ningún dispositivo conectado")
                            self.device_details.configure(text="No se encontraron dispositivos. Comprueba el cable, desbloquea el dispositivo y acepta la solicitud de confianza.", fg=MUTED)
                            self._append_log("No se encontraron dispositivos conectados.")
                    elif isinstance(result, str):
                        self._append_log(result)
                    elif isinstance(result, CommandResult):
                        if result.output:
                            self._append_log(result.output)
                        if result.returncode != 0:
                            messagebox.showerror("No se completó la acción", f"{label}\n\n{result.output or f'{result.command} terminó con código {result.returncode}.'}", parent=self.root)
                        else:
                            self._append_log("Acción completada.")
                    else:
                        self._append_log(str(result))
                else:
                    label, error = payload  # type: ignore[misc]
                    self._append_log(f"{label}: {error}")
                    messagebox.showerror("No se completó la acción", str(error), parent=self.root)
        except queue.Empty:
            pass
        self.root.after(120, self._drain_events)

    def discover(self) -> None:
        self._start_job("Buscando dispositivos…", self.tools.discover)

    def _require_device(self) -> Device | None:
        if self.selected_device is None:
            messagebox.showinfo("Conecta un dispositivo", "Pulsa Buscar y selecciona un iPhone o iPad conectado.", parent=self.root)
        return self.selected_device

    def create_backup(self) -> None:
        device = self._require_device()
        if not device:
            return
        directory = filedialog.askdirectory(title="Elige dónde guardar el respaldo")
        if directory:
            self._start_job("Creando respaldo completo…", lambda: self.tools.backup(device, directory, self._append_log))

    def restore_backup(self) -> None:
        device = self._require_device()
        if not device:
            return
        directory = filedialog.askdirectory(title="Selecciona la carpeta del respaldo")
        if not directory:
            return
        confirmed = messagebox.askyesno(
            "Confirmar restauración",
            "La restauración reemplaza datos del dispositivo con el contenido del respaldo seleccionado.\n\nAsegúrate de que la carpeta contiene una copia válida. ¿Quieres continuar?",
            icon="warning",
            parent=self.root,
        )
        if confirmed:
            self._start_job("Restaurando respaldo…", lambda: self.tools.restore(device, directory, self._append_log))

    def install_ipa(self) -> None:
        device = self._require_device()
        if not device:
            return
        ipa_path = filedialog.askopenfilename(title="Selecciona un archivo IPA", filetypes=[("Aplicación iOS", "*.ipa"), ("Todos los archivos", "*.*")])
        if ipa_path:
            self._start_job("Instalando aplicación…", lambda: self.tools.install_ipa(device, ipa_path, self._append_log))

    def restart_device(self) -> None:
        device = self._require_device()
        if not device:
            return
        if messagebox.askyesno("Reiniciar dispositivo", f"¿Reiniciar {device.name}?", parent=self.root):
            self._start_job("Reiniciando dispositivo…", lambda: self.tools.restart(device, self._append_log))

    def export_info(self) -> None:
        device = self._require_device()
        if not device:
            return
        suggested = f"{device.name.replace(' ', '-')}-informacion.json"
        path = filedialog.asksaveasfilename(title="Guardar información del dispositivo", defaultextension=".json", initialfile=suggested, filetypes=[("Archivo JSON", "*.json")])
        if not path:
            return

        def work() -> str:
            info = self.tools.export_info(device)
            self.tools.save_info(path, device, info)
            return f"Informe guardado en:\n{path}"

        self._start_job("Exportando información…", work)

    def open_supervision_guide(self) -> None:
        messagebox.showinfo(
            "Supervisión de dispositivos",
            "OpenDeviceDesk no puede activar la supervisión desde Windows. Apple documenta este proceso en Apple Configurator para Mac.\n\n"
            "Antes de preparar el dispositivo, haz una copia de seguridad. Preparar o cambiar la identidad de supervisión puede requerir borrar y preparar el dispositivo de nuevo.\n\n"
            "Se abrirá la guía oficial de Apple.",
            parent=self.root,
        )
        webbrowser.open(
            "https://support.apple.com/guide/apple-configurator-mac/prepare-an-iphone-ipad-or-apple-tv-manually-cad99bc2a859/2.21/mac/15.7"
        )


def main() -> None:
    root = tk.Tk()
    OpenDeviceDesk(root)
    root.mainloop()
