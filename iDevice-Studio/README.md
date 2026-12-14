# iDevice Studio

A Windows desktop starter project for managing connected iPhone and iPad devices.

## Included in this starter build
- PySide6 desktop interface with light/dark theme and English, Ukrainian, Russian, Spanish UI labels.
- USB device detection and basic device details through `idevice_id` and `ideviceinfo`.
- Restart, shutdown and Recovery commands when the matching libimobiledevice tools are installed.
- IPSW catalogue lookup and firmware download from the ipsw.me API.
- IPA installation through `ideviceinstaller`, when installed.
- DFU guide page and screen-mirroring placeholder.

## Important limitations
This is an initial working project, not a finished 3uTools replacement. iOS does not expose every field on every version. Battery health/charge, free storage, serial/IMEI/MEID, processor and RAM may be unavailable depending on device, iOS version, drivers and command-line tools. Processor/RAM are only mapped for a limited set of known models; unknown models are shown as unavailable rather than guessed.

Firmware download is implemented. The destructive restore action is deliberately not wired to a restore command yet. A tested restore backend and device-specific validation are required before enabling it. Screen mirroring for iOS 6–15 is also a placeholder; iOS 16+ is reported as unsupported as requested.

## Requirements
- Windows 10/11 x64
- Python 3.11 or 3.12 for running from source
- iTunes or Apple Devices app and Apple Mobile Device drivers
- `libimobiledevice` command-line tools on PATH (`idevice_id`, `ideviceinfo`, `idevicediagnostics`, `ideviceenterrecovery`, optional `ideviceinstaller`)
- For IPA installation, a compatible `ideviceinstaller` build and a device that accepts the app.

Connect by USB, unlock the device, and tap **Trust This Computer**.

## Run from source
```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

## Build EXE locally
```powershell
py -m PyInstaller --noconfirm --clean --windowed --name "iDevice Studio" --icon assets/iDeviceStudio.ico --add-data "assets;assets" app.py
```
The executable will be in `dist/iDevice Studio/`.

## GitHub Actions
Upload this folder to a new GitHub repository. The workflow at `.github/workflows/build-windows.yml` builds a Windows executable and uploads it as a downloadable artifact. Download and unzip the artifact from the Actions run.

## Installer
`installer/iDeviceStudio.iss` is an Inno Setup script. It expects the PyInstaller output folder at `dist/iDevice Studio`. The installer wizard is in English and includes the Apple driver prerequisite notice. It does not bundle Apple's proprietary drivers.
