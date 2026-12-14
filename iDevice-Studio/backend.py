"""Device access via pymobiledevice3 (talks to Apple Mobile Device Service / usbmuxd)."""
import os, sys, shutil, subprocess
from pathlib import Path
import requests
from models_db import lookup, storage_tier


def list_udids():
    from pymobiledevice3.usbmux import list_devices
    return [d.serial for d in list_devices() if getattr(d, "connection_type", "USB") == "USB"]


def _drop_stale_record(udid):
    p = Path(os.environ.get("ProgramData", r"C:\\ProgramData")) / "Apple" / "Lockdown" / (udid + ".plist")
    try:
        if p.exists():
            p.unlink()
            return True
    except PermissionError:
        raise RuntimeError("Outdated pairing record. Run iDevice Studio as administrator, or delete this file: %s" % p)
    return False


def _lockdown(udid):
    from pymobiledevice3.lockdown import create_using_usbmux
    try:
        return create_using_usbmux(serial=udid)
    except Exception as e:
        # Error 183: a stale pairing record already exists in the Apple Lockdown folder
        if "183" in str(e) and _drop_stale_record(udid):
            return create_using_usbmux(serial=udid)
        raise


def _find_power_source(io):
    if isinstance(io, list):
        for x in io:
            r = _find_power_source(x)
            if r:
                return r
        return None
    if isinstance(io, dict):
        if "DesignCapacity" in io or "CycleCount" in io:
            return io
        for v in io.values():
            r = _find_power_source(v)
            if r:
                return r
    return None


def read_info(udid):
    ld = _lockdown(udid)
    v = dict(ld.all_values)
    ident = v.get("ProductType", "")
    name, chip, ram = lookup(ident)
    info = {
        "udid": udid, "tech": ident, "official": name or ident,
        "ios": v.get("ProductVersion"), "build": v.get("BuildVersion"),
        "serial": v.get("SerialNumber"),
        "imei": v.get("InternationalMobileEquipmentIdentity"),
        "meid": v.get("MobileEquipmentIdentifier"),
        "chip": chip or v.get("CPUArchitecture"), "ram": ram,
        "name": v.get("DeviceName"),
        "level": None, "charging": None, "health": None, "cycles": None,
        "total": None, "free": None, "total_bytes": None, "free_bytes": None,
    }
    try:
        b = ld.get_value("com.apple.mobile.battery") or {}
        info["level"] = b.get("BatteryCurrentCapacity")
        info["charging"] = b.get("BatteryIsCharging")
    except Exception:
        pass
    try:
        d = ld.get_value("com.apple.disk_usage") or {}
        tb = d.get("TotalDiskCapacity") or d.get("TotalDataCapacity")
        fb = d.get("AmountDataAvailable") or d.get("TotalDataAvailable")
        if tb:
            info["total_bytes"] = tb
            info["total"] = "%d GB" % storage_tier(tb)
        if fb:
            info["free_bytes"] = fb
            info["free"] = "%.1f GB" % (fb / 1e9)
    except Exception:
        pass
    try:
        from pymobiledevice3.services.diagnostics import DiagnosticsService
        io = DiagnosticsService(lockdown=ld).ioregistry(ioclass="IOPMPowerSource")
        ps = _find_power_source(io)
        if ps:
            design = ps.get("DesignCapacity")
            cur = ps.get("NominalChargeCapacity") or ps.get("AppleRawMaxCapacity")
            if design and cur:
                info["health"] = min(100, round(cur * 100 / design))
            info["cycles"] = ps.get("CycleCount")
    except Exception:
        pass
    return info


def power_action(udid, action):
    ld = _lockdown(udid)
    if action == "recovery":
        ld.enter_recovery()
        return
    from pymobiledevice3.services.diagnostics import DiagnosticsService
    d = DiagnosticsService(lockdown=ld)
    d.restart() if action == "reboot" else d.shutdown()


def install_ipa(udid, path):
    from pymobiledevice3.services.installation_proxy import InstallationProxyService
    InstallationProxyService(lockdown=_lockdown(udid)).install_from_local(path)


class Screenshotter:
    def __init__(self, udid):
        self.ld = _lockdown(udid)
        try:
            from pymobiledevice3.services.screenshot import ScreenshotService
            self.svc = ScreenshotService(lockdown=self.ld)
        except Exception:
            self._mount()
            from pymobiledevice3.services.screenshot import ScreenshotService
            self.svc = ScreenshotService(lockdown=self.ld)

    def _mount(self):
        from pymobiledevice3.services.mobile_image_mounter import auto_mount
        auto_mount(self.ld)

    def grab(self):
        try:
            return self.svc.take_screenshot()
        except Exception:
            self._mount()
            from pymobiledevice3.services.screenshot import ScreenshotService
            self.svc = ScreenshotService(lockdown=self.ld)
            return self.svc.take_screenshot()


def _vkey(v):
    return tuple(int(x) if x.isdigit() else 0 for x in str(v).split("."))


def fetch_firmwares(ident):
    r = requests.get("https://api.ipsw.me/v4/device/%s?type=ipsw" % ident, timeout=25)
    r.raise_for_status()
    fws = r.json().get("firmwares", [])
    fws.sort(key=lambda f: _vkey(f.get("version", "0")), reverse=True)
    return fws


def download_dir():
    p = Path.home() / "Downloads" / "iDevice Studio"
    p.mkdir(parents=True, exist_ok=True)
    return p


def download_file(url, progress=None):
    dest = download_dir() / url.split("/")[-1]
    with requests.get(url, stream=True, timeout=30) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        if dest.exists() and total and dest.stat().st_size == total:
            if progress:
                progress(100)
            return str(dest)
        got = 0
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1024 * 512):
                f.write(chunk)
                got += len(chunk)
                if progress and total:
                    progress(int(got * 100 / total))
    return str(dest)


def find_restore_tool():
    base = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
    for c in (base / "tools" / "idevicerestore.exe", base / "idevicerestore.exe", base / "tools" / "idevicerestore"):
        if c.exists():
            return str(c)
    return shutil.which("idevicerestore")


def setup_libusb():
    """Make the bundled libusb DLL visible (needed to talk to DFU/Recovery mode)."""
    try:
        import libusb_package
        p = libusb_package.get_library_path()
        if p:
            d = str(Path(str(p)).parent)
            os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
            if hasattr(os, "add_dll_directory"):
                os.add_dll_directory(d)
    except Exception:
        pass


def run_restore_builtin(ipsw, erase, on_line):
    import io, logging

    class W(io.TextIOBase):
        buf = ""
        def write(self, x):
            self.buf += x
            while "\n" in self.buf:
                ln, self.buf = self.buf.split("\n", 1)
                if ln.strip():
                    on_line(ln.rstrip())
            return len(x)
        def flush(self):
            pass
        def fileno(self):
            return _dev.fileno()
        def isatty(self):
            return False

    _dev = open(os.devnull, "w")
    w = W()
    h = logging.StreamHandler(w)
    root = logging.getLogger()
    root.addHandler(h)
    old = (sys.stdout, sys.stderr, sys.stdin)
    sys.stdout = sys.stderr = w
    sys.stdin = open(os.devnull, "r")
    try:
        from pymobiledevice3.__main__ import cli
        args = ["restore", "update", "-i", ipsw] + (["--erase"] if erase else [])
        try:
            cli.main(args=args, standalone_mode=False)
            return 0
        except SystemExit as e:
            return e.code or 0
    finally:
        sys.stdout, sys.stderr, sys.stdin = old
        root.removeHandler(h)


def run_restore(tool, ipsw, erase, on_line):
    if not tool:
        return run_restore_builtin(ipsw, erase, on_line)
    cmd = [tool] + (["-e"] if erase else []) + [ipsw]
    flags = 0x08000000 if os.name == "nt" else 0
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         errors="replace", creationflags=flags)
    for line in p.stdout:
        on_line(line.rstrip())
    return p.wait()
