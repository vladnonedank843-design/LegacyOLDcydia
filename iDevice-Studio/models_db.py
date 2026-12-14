"""Apple device model table: technical id -> (official name, chip, RAM)."""
P = {}

def _a(ids, name, chip, ram):
    for i in ids.split():
        P[i] = (name, chip, ram)

_a("iPhone1,1", "iPhone 2G", "Samsung S5L8900", "128 MB")
_a("iPhone1,2", "iPhone 3G", "Samsung S5L8900", "128 MB")
_a("iPhone2,1", "iPhone 3GS", "Samsung S5L8920", "256 MB")
_a("iPhone3,1 iPhone3,2 iPhone3,3", "iPhone 4", "Apple A4", "512 MB")
_a("iPhone4,1", "iPhone 4S", "Apple A5", "512 MB")
_a("iPhone5,1 iPhone5,2", "iPhone 5", "Apple A6", "1 GB")
_a("iPhone5,3 iPhone5,4", "iPhone 5c", "Apple A6", "1 GB")
_a("iPhone6,1 iPhone6,2", "iPhone 5s", "Apple A7", "1 GB")
_a("iPhone7,1", "iPhone 6 Plus", "Apple A8", "1 GB")
_a("iPhone7,2", "iPhone 6", "Apple A8", "1 GB")
_a("iPhone8,1", "iPhone 6s", "Apple A9", "2 GB")
_a("iPhone8,2", "iPhone 6s Plus", "Apple A9", "2 GB")
_a("iPhone8,4", "iPhone SE (1st gen)", "Apple A9", "2 GB")
_a("iPhone9,1 iPhone9,3", "iPhone 7", "Apple A10 Fusion", "2 GB")
_a("iPhone9,2 iPhone9,4", "iPhone 7 Plus", "Apple A10 Fusion", "3 GB")
_a("iPhone10,1 iPhone10,4", "iPhone 8", "Apple A11 Bionic", "2 GB")
_a("iPhone10,2 iPhone10,5", "iPhone 8 Plus", "Apple A11 Bionic", "3 GB")
_a("iPhone10,3 iPhone10,6", "iPhone X", "Apple A11 Bionic", "3 GB")
_a("iPhone11,2", "iPhone XS", "Apple A12 Bionic", "4 GB")
_a("iPhone11,4 iPhone11,6", "iPhone XS Max", "Apple A12 Bionic", "4 GB")
_a("iPhone11,8", "iPhone XR", "Apple A12 Bionic", "3 GB")
_a("iPhone12,1", "iPhone 11", "Apple A13 Bionic", "4 GB")
_a("iPhone12,3", "iPhone 11 Pro", "Apple A13 Bionic", "4 GB")
_a("iPhone12,5", "iPhone 11 Pro Max", "Apple A13 Bionic", "4 GB")
_a("iPhone12,8", "iPhone SE (2nd gen)", "Apple A13 Bionic", "3 GB")
_a("iPhone13,1", "iPhone 12 mini", "Apple A14 Bionic", "4 GB")
_a("iPhone13,2", "iPhone 12", "Apple A14 Bionic", "4 GB")
_a("iPhone13,3", "iPhone 12 Pro", "Apple A14 Bionic", "6 GB")
_a("iPhone13,4", "iPhone 12 Pro Max", "Apple A14 Bionic", "6 GB")
_a("iPhone14,4", "iPhone 13 mini", "Apple A15 Bionic", "4 GB")
_a("iPhone14,5", "iPhone 13", "Apple A15 Bionic", "4 GB")
_a("iPhone14,2", "iPhone 13 Pro", "Apple A15 Bionic", "6 GB")
_a("iPhone14,3", "iPhone 13 Pro Max", "Apple A15 Bionic", "6 GB")
_a("iPhone14,6", "iPhone SE (3rd gen)", "Apple A15 Bionic", "4 GB")
_a("iPhone14,7", "iPhone 14", "Apple A15 Bionic", "6 GB")
_a("iPhone14,8", "iPhone 14 Plus", "Apple A15 Bionic", "6 GB")
_a("iPhone15,2", "iPhone 14 Pro", "Apple A16 Bionic", "6 GB")
_a("iPhone15,3", "iPhone 14 Pro Max", "Apple A16 Bionic", "6 GB")
_a("iPhone15,4", "iPhone 15", "Apple A16 Bionic", "6 GB")
_a("iPhone15,5", "iPhone 15 Plus", "Apple A16 Bionic", "6 GB")
_a("iPhone16,1", "iPhone 15 Pro", "Apple A17 Pro", "8 GB")
_a("iPhone16,2", "iPhone 15 Pro Max", "Apple A17 Pro", "8 GB")
_a("iPhone17,3", "iPhone 16", "Apple A18", "8 GB")
_a("iPhone17,4", "iPhone 16 Plus", "Apple A18", "8 GB")
_a("iPhone17,1", "iPhone 16 Pro", "Apple A18 Pro", "8 GB")
_a("iPhone17,2", "iPhone 16 Pro Max", "Apple A18 Pro", "8 GB")
_a("iPhone17,5", "iPhone 16e", "Apple A18", "8 GB")
_a("iPhone18,3", "iPhone 17", "Apple A19", "8 GB")
_a("iPhone18,1", "iPhone 17 Pro", "Apple A19 Pro", "12 GB")
_a("iPhone18,2", "iPhone 17 Pro Max", "Apple A19 Pro", "12 GB")
_a("iPhone18,4", "iPhone Air", "Apple A19 Pro", "12 GB")

_a("iPod5,1", "iPod touch (5th gen)", "Apple A5", "256 MB")
_a("iPod7,1", "iPod touch (6th gen)", "Apple A8", "1 GB")
_a("iPod9,1", "iPod touch (7th gen)", "Apple A10 Fusion", "2 GB")

_a("iPad1,1", "iPad (1st gen)", "Apple A4", "256 MB")
_a("iPad2,1 iPad2,2 iPad2,3 iPad2,4", "iPad 2", "Apple A5", "512 MB")
_a("iPad3,1 iPad3,2 iPad3,3", "iPad (3rd gen)", "Apple A5X", "1 GB")
_a("iPad3,4 iPad3,5 iPad3,6", "iPad (4th gen)", "Apple A6X", "1 GB")
_a("iPad4,1 iPad4,2 iPad4,3", "iPad Air", "Apple A7", "1 GB")
_a("iPad5,3 iPad5,4", "iPad Air 2", "Apple A8X", "2 GB")
_a("iPad2,5 iPad2,6 iPad2,7", "iPad mini", "Apple A5", "512 MB")
_a("iPad4,4 iPad4,5 iPad4,6", "iPad mini 2", "Apple A7", "1 GB")
_a("iPad4,7 iPad4,8 iPad4,9", "iPad mini 3", "Apple A7", "1 GB")
_a("iPad5,1 iPad5,2", "iPad mini 4", "Apple A8", "2 GB")
_a("iPad6,3 iPad6,4", "iPad Pro 9.7-inch", "Apple A9X", "2 GB")
_a("iPad6,7 iPad6,8", "iPad Pro 12.9-inch (1st gen)", "Apple A9X", "4 GB")
_a("iPad6,11 iPad6,12", "iPad (5th gen)", "Apple A9", "2 GB")
_a("iPad7,5 iPad7,6", "iPad (6th gen)", "Apple A10 Fusion", "2 GB")
_a("iPad7,11 iPad7,12", "iPad (7th gen)", "Apple A10 Fusion", "3 GB")
_a("iPad11,6 iPad11,7", "iPad (8th gen)", "Apple A12 Bionic", "3 GB")
_a("iPad12,1 iPad12,2", "iPad (9th gen)", "Apple A13 Bionic", "3 GB")
_a("iPad13,18 iPad13,19", "iPad (10th gen)", "Apple A14 Bionic", "4 GB")
_a("iPad11,1 iPad11,2", "iPad mini (5th gen)", "Apple A12 Bionic", "3 GB")
_a("iPad14,1 iPad14,2", "iPad mini (6th gen)", "Apple A15 Bionic", "4 GB")
_a("iPad11,3 iPad11,4", "iPad Air (3rd gen)", "Apple A12 Bionic", "3 GB")
_a("iPad13,1 iPad13,2", "iPad Air (4th gen)", "Apple A14 Bionic", "4 GB")
_a("iPad13,16 iPad13,17", "iPad Air (5th gen)", "Apple M1", "8 GB")


def lookup(ident):
    return P.get(ident, (None, None, None))


def design(ident):
    """Return a drawing style for the device picture."""
    try:
        fam = ident.rstrip("0123456789,")
        major, minor = [int(x) for x in ident[len(fam):].split(",")]
    except Exception:
        return "phone_notch"
    if fam == "iPod":
        return "ipod"
    if fam == "iPad":
        return "ipad_full" if major in (8, 13, 14, 15, 16, 17) else "ipad_home"
    if major <= 4:
        return "phone_old"
    if major <= 9:
        return "phone_home"
    if major == 10:
        return "phone_notch" if minor in (3, 6) else "phone_home"
    if major == 12 and minor == 8:
        return "phone_home"
    if major == 14:
        if minor == 6:
            return "phone_home"
        return "phone_island" if minor in () else "phone_notch"
    if major <= 13:
        return "phone_notch"
    if major == 15:
        return "phone_island" if minor >= 4 or minor in (2, 3) else "phone_notch"
    if major == 17 and minor == 5:
        return "phone_notch"
    return "phone_island"


def storage_tier(total_bytes):
    gb = total_bytes / 1e9
    for t in (4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048):
        if gb <= t * 1.01:
            return t
    return int(gb)
