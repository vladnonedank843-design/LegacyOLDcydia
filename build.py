"""Builds iDevice Studio.exe with PyInstaller, bundling all package metadata."""
import importlib.metadata as md
import importlib.util as iu
import PyInstaller.__main__ as pi

SKIP = {"pyinstaller", "pyinstaller-hooks-contrib", "pip", "setuptools", "wheel", "altgraph", "pefile", "pywin32-ctypes"}
args = ["app.py", "--noconfirm", "--clean", "--windowed", "--name", "iDevice Studio",
        "--icon", "assets/iDeviceStudio.ico", "--add-data", "assets;assets", "--uac-admin"]
for m in ("pymobiledevice3", "pyimg4", "ipsw_parser", "libusb_package", "usb", "developer_disk_image", "pycrashreport"):
    if iu.find_spec(m):
        args += ["--collect-all", m]
for m in ("win32security", "win32api", "win32con", "win32file", "pywintypes"):
    args += ["--hidden-import", m]
names = {d.metadata["Name"] for d in md.distributions() if d.metadata["Name"]}
for n in sorted(names):
    if n.lower().replace("_", "-") not in SKIP and not n.lower().startswith("pyside6") and not n.lower().startswith("shiboken"):
        args += ["--copy-metadata", n]
pi.run(args)
