# iDevice Studio

Apple device toolkit for Windows: device info, firmware download (ipsw.me), screen mirror (iOS 15 and older), IPA sideload, DFU guide. Themes: light/dark. Languages: Ukrainian, English, Russian, Spanish.

Requires iTunes (or Apple Devices) and Apple Mobile Device drivers on the PC.

Run from source: `pip install -r requirements.txt` then `python app.py`.
Build: GitHub Actions workflow "Build iDevice Studio" produces the installer and a portable folder.

Flashing uses `idevicerestore.exe`: put it into a `tools` folder next to `iDevice Studio.exe`.
