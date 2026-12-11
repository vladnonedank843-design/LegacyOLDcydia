#!/bin/bash
# BackOS: Debian 12 + ядро Linux + GNOME (macOS-стиль, WhiteSur) + нативные приложения -> гибридный BIOS/UEFI ISO
set -euo pipefail
[ $EUID = 0 ] || { echo "Запусти: sudo ./build.sh"; exit 1; }
HERE=$(cd "$(dirname "$0")" && pwd); W=${W:-/tmp/backos-build}; R=$W/rootfs
apt-get update && apt-get install -y debootstrap squashfs-tools xorriso grub-pc-bin grub-efi-amd64-bin grub-common mtools dosfstools
cleanup(){ umount -lf $R/dev $R/proc $R/sys 2>/dev/null || true; }
trap cleanup EXIT
rm -rf $W; mkdir -p $R $W/iso/live $W/iso/boot/grub
debootstrap --arch=amd64 --variant=minbase --components=main,contrib,non-free-firmware bookworm $R http://deb.debian.org/debian
mkdir -p $R/usr/share/plymouth/themes/backos
cp $HERE/plymouth/* $R/usr/share/plymouth/themes/backos/
mkdir -p $R/usr/share/icons && cp -r $HERE/icons/BackOS $R/usr/share/icons/
cp /etc/resolv.conf $R/etc/resolv.conf
mount --bind /dev $R/dev; mount -t proc proc $R/proc; mount -t sysfs sys $R/sys
chroot $R /bin/bash -e <<'CH'
export DEBIAN_FRONTEND=noninteractive LANG=C
cat >/etc/apt/sources.list <<E
deb http://deb.debian.org/debian bookworm main contrib non-free-firmware
deb http://deb.debian.org/debian bookworm-updates main contrib non-free-firmware
deb http://security.debian.org/debian-security bookworm-security main contrib non-free-firmware
E
apt-get update
# система, загрузка, драйверы, прошивки
apt-get install -y --no-install-recommends linux-image-amd64 live-boot live-boot-initramfs-tools systemd-sysv udev dbus kmod sudo policykit-1 \
 plymouth plymouth-themes firmware-linux firmware-iwlwifi firmware-atheros firmware-realtek network-manager ntfs-3g exfatprogs dosfstools udisks2 gvfs gvfs-backends \
 pipewire pipewire-pulse wireplumber alsa-utils xserver-xorg-core xserver-xorg-input-libinput xserver-xorg-video-all libgl1-mesa-dri curl git ca-certificates
# рабочий стол GNOME
apt-get install -y --no-install-recommends gdm3 gnome-shell gnome-session gnome-control-center gnome-tweaks gnome-shell-extension-dashtodock \
 nautilus gnome-themes-extra adwaita-icon-theme librsvg2-common libgtk-3-bin fonts-inter fonts-noto-core fonts-noto-color-emoji dconf-cli sassc libglib2.0-dev-bin imagemagick
# приложения
apt-get install -y --no-install-recommends gnome-calculator gnome-terminal rhythmbox vlc eog gnome-calendar gnome-clocks file-roller \
 gnome-disk-utility gparted gnome-system-monitor hardinfo zip unzip p7zip-full unrar-free nano htop pciutils usbutils firefox-esr firefox-esr-l10n-ru bluez libspa-0.2-bluetooth rfkill wpasupplicant xdg-utils firmware-brcm80211 firmware-misc-nonfree firmware-mediatek
useradd -m -s /bin/bash -G audio,video,plugdev,sudo,netdev back; passwd -d back
echo backos >/etc/hostname
# автовход и права на диски без пароля
printf '[daemon]\nAutomaticLoginEnable=true\nAutomaticLogin=back\n' >/etc/gdm3/daemon.conf
cat >/etc/polkit-1/rules.d/49-backos.rules <<E
polkit.addRule(function(a,s){ if (s.isInGroup("sudo")) return polkit.Result.YES; });
E
echo 'back ALL=(ALL) NOPASSWD:ALL' >/etc/sudoers.d/back
# тема macOS (WhiteSur)
cd /tmp
git clone --depth 1 https://github.com/vinceliuice/WhiteSur-gtk-theme && ./WhiteSur-gtk-theme/install.sh -d /usr/share/themes -c Dark -l || true
gtk-update-icon-cache -f /usr/share/icons/BackOS || true
rm -rf /tmp/WhiteSur-*
# обои с логотипом
mkdir -p /usr/share/backgrounds
mkdir -p /usr/share/gnome-background-properties
rm -rf /usr/share/backgrounds/gnome /usr/share/desktop-base /usr/share/gnome-background-properties/* /usr/share/images/vendor-logos /usr/share/pixmaps/debian-logo*
n=0
for g in '#0f1b3d-#5b2fc9' '#0b0b12-#2a2a4a' '#ff7e5f-#6a3fd8'; do
 n=$((n+1))
 convert -size 3840x2160 gradient:"$g" -gravity center \( /usr/share/plymouth/themes/backos/logo.png -resize 900x -fuzz 20% -transparent black \) -composite /usr/share/backgrounds/backos$n.png || true
done
cat >/usr/share/gnome-background-properties/backos.xml <<E
<?xml version="1.0"?>
<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">
<wallpapers>
<wallpaper><name>BackOS Blue</name><filename>/usr/share/backgrounds/backos1.png</filename><options>zoom</options></wallpaper>
<wallpaper><name>BackOS Night</name><filename>/usr/share/backgrounds/backos2.png</filename><options>zoom</options></wallpaper>
<wallpaper><name>BackOS Sunset</name><filename>/usr/share/backgrounds/backos3.png</filename><options>zoom</options></wallpaper>
</wallpapers>
E
sed -i 's/^PRETTY_NAME=.*/PRETTY_NAME="BackOS"/;s/^NAME=.*/NAME="BackOS"/;/^LOGO=/d;/^HOME_URL=/d;/^SUPPORT_URL=/d;/^BUG_REPORT_URL=/d' /etc/os-release
echo "BackOS \\n \\l" >/etc/issue
mkdir -p /etc/dconf/db/gdm.d
printf 'user-db:user\nsystem-db:gdm\nfile-db:/usr/share/gdm/greeter-dconf-defaults\n' >/etc/dconf/profile/gdm
printf "[org/gnome/login-screen]\nlogo=''\n" >/etc/dconf/db/gdm.d/00-backos
# настройки по умолчанию (всё меняется в «Параметрах» и «Доп. настройках»)
mkdir -p /etc/dconf/profile /etc/dconf/db/local.d
printf 'user-db:user\nsystem-db:local\n' >/etc/dconf/profile/user
cat >/etc/dconf/db/local.d/00-backos <<E
[org/gnome/desktop/interface]
gtk-theme='WhiteSur-Dark'
icon-theme='BackOS'
color-scheme='prefer-dark'
font-name='Inter 10'
enable-animations=true
[org/gnome/desktop/background]
picture-uri='file:///usr/share/backgrounds/backos1.png'
picture-uri-dark='file:///usr/share/backgrounds/backos1.png'
picture-options='zoom'
[org/gnome/desktop/wm/preferences]
button-layout='close,minimize,maximize:'
[org/gnome/shell]
enabled-extensions=['dash-to-dock@micxgx.gmail.com']
favorite-apps=['firefox-esr.desktop','org.gnome.Calculator.desktop','org.gnome.Terminal.desktop','org.gnome.Rhythmbox3.desktop','vlc.desktop','org.gnome.eog.desktop','org.gnome.Calendar.desktop','org.gnome.clocks.desktop','org.gnome.FileRoller.desktop','org.gnome.DiskUtility.desktop','gparted.desktop','gnome-system-monitor.desktop','hardinfo.desktop','org.gnome.Nautilus.desktop','org.gnome.Settings.desktop','org.gnome.tweaks.desktop']
[org/gnome/shell/extensions/dash-to-dock]
dock-position='BOTTOM'
extend-height=false
dock-fixed=false
transparency-mode='DYNAMIC'
animate-show-apps=true
[org/gnome/desktop/screensaver]
lock-enabled=false
[org/gnome/desktop/session]
idle-delay=uint32 0
E
dconf update
systemctl enable gdm3 NetworkManager bluetooth
echo FRAMEBUFFER=y >/etc/initramfs-tools/conf.d/splash
plymouth-set-default-theme -R backos
apt-get clean; rm -rf /var/lib/apt/lists/*
CH
cleanup
cp $(ls $R/boot/vmlinuz-* | tail -1) $W/iso/live/vmlinuz
cp $(ls $R/boot/initrd.img-* | tail -1) $W/iso/live/initrd
mksquashfs $R $W/iso/live/filesystem.squashfs -comp zstd -Xcompression-level 15 -e boot
cat >$W/iso/boot/grub/grub.cfg <<'E'
set timeout=2
set timeout_style=hidden
menuentry "BackOS" {
  linux /live/vmlinuz boot=live quiet splash loglevel=0 vt.global_cursor_default=0
  initrd /live/initrd
}
menuentry "BackOS (safe graphics)" {
  linux /live/vmlinuz boot=live nomodeset splash
  initrd /live/initrd
}
E
grub-mkrescue -o $HERE/BackOS.iso $W/iso -- -volid BACKOS
echo "Готово: $HERE/BackOS.iso  (Rufus -> режим записи DD)"
