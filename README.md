# OpenDeviceDesk

Free, open source iPhone and iPad manager for Windows.

OpenDeviceDesk provides a desktop interface for common local maintenance tasks. It uses the open source tools from [libimobiledevice](https://github.com/libimobiledevice/libimobiledevice) and does not require a jailbreak.

> Independent project. Not affiliated with, sponsored by, or approved by Apple.

## Features in this release

- Find iPhone and iPad devices connected over USB and show their name, model, iOS/iPadOS version, and serial number.
- Create and restore local backups.
- Install compatible `.ipa` files.
- Restart a connected device.
- Export device information to JSON.
- Show a supervision guide that explains the Mac requirement and opens Apple's instructions. OpenDeviceDesk cannot enable supervision on Windows.
- Run as a Windows desktop application.

Compatibility depends on the iOS/iPadOS version, device pairing, and installed tools. Some operations require the device to be unlocked and the user to tap **Trust This Computer**.

## Requirements

1. Windows 10 or 11, 64-bit.
2. Apple Devices or iTunes installed to provide Apple's USB driver and device service.
3. Windows command-line tools from `libimobiledevice` available on `PATH`, or a folder containing these executables selected in the app:
   - `idevice_id.exe`
   - `ideviceinfo.exe`
   - `idevicebackup2.exe`
   - `ideviceinstaller.exe`
   - `idevicediagnostics.exe`

The [libimobiledevice Windows instructions](https://libimobiledevice.org/) describe how to build its tools with MSYS2. Its Windows notes say `usbmuxd` is not fully supported and Apple Mobile Device Support is required.

## Download

Windows builds are published on [GitHub Releases](https://github.com/raulillo98/OpenDeviceDesk/releases). Download `OpenDeviceDesk.exe`, install Apple Devices or iTunes and the required libimobiledevice tools, then connect and unlock the device and click **Buscar**.

## Supervision

OpenDeviceDesk cannot supervise a device from Windows. Apple's documented manual preparation flow uses Apple Configurator for Mac and a supervision identity. OpenDeviceDesk's **Supervisar (requiere Mac)** action opens Apple's guide instead of claiming to perform the operation.

Before preparing a device, make a backup. Apple notes that changing a supervision identity later requires erasing, preparing, and supervising the device again. See Apple's [manual preparation guide](https://support.apple.com/guide/apple-configurator-mac/prepare-an-iphone-ipad-or-apple-tv-manually-cad99bc2a859/2.21/mac/15.7) and [organization settings guide](https://support.apple.com/guide/apple-configurator-mac/cade65abdcd/mac).

## Run from source

Python 3.11 or later with Tkinter is required. From the project root:

```powershell
python run.py
```

To package a Windows executable locally:

```powershell
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconfirm --clean --windowed --onefile --name OpenDeviceDesk run.py
```

The output is `dist/OpenDeviceDesk.exe`. GitHub Actions builds and attaches the executable to a Release whenever a `v*` tag is pushed.

## Scope and limitations

OpenDeviceDesk covers a selection of common local operations. It does not replace every Apple Configurator for Mac capability. In particular, OpenDeviceDesk does not enable supervision, prepare devices for Apple Business Manager or Apple School Manager, create or apply Blueprints, activate devices offline, or revive/restore firmware.

Backups are saved only to the local folder you choose. OpenDeviceDesk does not upload them. This version has no password field for encrypted backups, so some protected backups may need additional tool configuration.

## Security and privacy

- Device data is read only when you choose an action.
- Backups are written to the local path you select.
- OpenDeviceDesk does not send telemetry or data to its maintainers.
- Restoring a backup replaces data on the device and requires an explicit confirmation.
- The app does not attempt to remove Activation Lock, bypass passcodes, or evade organization management controls.

See [SECURITY.md](SECURITY.md) to report a vulnerability.

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). For compatibility reports, include the device model, OS version, and libimobiledevice version. Do not post serial numbers, UDIDs, or backup contents.

## License

OpenDeviceDesk is distributed under the MIT License. libimobiledevice tools and other dependencies keep their own licenses.
