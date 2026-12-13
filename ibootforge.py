#!/usr/bin/env python3
"""
iBootForge 1.1 — прошивка iPhone с автоскачиванием IPSW с ipsw.me.

Прошивку выполняет открытый idevicerestore (libimobiledevice).
Утилиты ищутся: рядом со скриптом -> в папке tools -> в PATH.
Нужны: idevicerestore, idevice_id, ideviceinfo (+ драйвер Apple на Windows).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import urllib.request
from tkinter import filedialog, messagebox

import customtkinter as ctk

API = "https://api.ipsw.me/v4/device/{}?type=ipsw"
CACHE = os.path.join(os.path.expanduser("~"), "iBootForge", "IPSW")
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # без чёрных окон на Windows

BG, PANEL, PANEL_2 = "#0B0F1A", "#131A2B", "#1A2340"
ACCENT, ACCENT_2 = "#FF7A1A", "#FFB347"
TEXT, MUTED, OK, BAD = "#EAF0FF", "#8A96B5", "#3DDC97", "#FF5C6C"

ctk.set_appearance_mode("dark")


def search_dirs():
    dirs = [os.path.dirname(os.path.abspath(sys.argv[0]))]
    if hasattr(sys, "_MEIPASS"):  # внутри собранного .exe
        dirs.append(sys._MEIPASS)
    return dirs + [os.path.join(d, "tools") for d in dirs]


def tool(name):
    for d in search_dirs():
        for cand in (os.path.join(d, name), os.path.join(d, name + ".exe")):
            if os.path.exists(cand):
                return cand
    return shutil.which(name)


def run(cmd, timeout=10):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout, creationflags=NOWIN)
        return r.stdout.strip()
    except Exception:
        return ""


def vkey(v):
    return [int(x) if x.isdigit() else 0 for x in v.split(".")]


def human(n):
    return f"{n / 1024 / 1024 / 1024:.2f} ГБ" if n else "?"


class App(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BG)
        self.title("iBootForge")
        self.geometry("960x720")
        self.iconbitmap(default="") if os.name == "nt" and os.path.exists("iBootForge.ico") else None
        self.minsize(860, 660)

        self.firmwares, self.fw_map = [], {}
        self.local_ipsw = ""
        self.product = ""
        self.mode = tk.StringVar(value="update")
        self.proc = None
        self.busy = False

        self.build_sidebar()
        self.build_main()
        self.refresh_device()
        self.after(4000, self.auto_poll)

    # ---------------- UI ----------------
    def build_sidebar(self):
        side = ctk.CTkFrame(self, width=230, fg_color=PANEL, corner_radius=0)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        logo = ctk.CTkFrame(side, fg_color="transparent")
        logo.pack(pady=(28, 6), padx=20, anchor="w")
        ctk.CTkLabel(logo, text="⚡", font=("Segoe UI Emoji", 34),
                     text_color=ACCENT).pack(side="left")
        ctk.CTkLabel(logo, text="iBoot", font=("Segoe UI", 26, "bold"),
                     text_color=TEXT).pack(side="left", padx=(6, 0))
        ctk.CTkLabel(logo, text="Forge", font=("Segoe UI", 26, "bold"),
                     text_color=ACCENT).pack(side="left")
        ctk.CTkLabel(side, text="Прошивка iPhone без лишнего",
                     font=("Segoe UI", 12), text_color=MUTED).pack(padx=22, anchor="w")

        card = ctk.CTkFrame(side, fg_color=PANEL_2, corner_radius=16)
        card.pack(fill="x", padx=16, pady=28)
        self.dot = ctk.CTkLabel(card, text="●", text_color=BAD, font=("Segoe UI", 16))
        self.dot.pack(anchor="w", padx=14, pady=(14, 0))
        self.dev_name = ctk.CTkLabel(card, text="Устройство не найдено",
                                     font=("Segoe UI", 14, "bold"), text_color=TEXT,
                                     wraplength=170, justify="left")
        self.dev_name.pack(anchor="w", padx=14)
        self.dev_info = ctk.CTkLabel(card, text="Подключите iPhone по USB",
                                     font=("Segoe UI", 11), text_color=MUTED,
                                     wraplength=170, justify="left")
        self.dev_info.pack(anchor="w", padx=14, pady=(2, 14))

        ctk.CTkButton(side, text="⟳  Обновить", height=38, corner_radius=12,
                      fg_color=PANEL_2, hover_color="#243059", text_color=TEXT,
                      command=self.refresh_device).pack(fill="x", padx=16)
        ctk.CTkLabel(side, text="v1.1 • прошивки с ipsw.me",
                     font=("Segoe UI", 10), text_color=MUTED).pack(side="bottom", pady=14)

    def card(self, parent, title):
        c = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=18)
        c.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(c, text=title, font=("Segoe UI", 13, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=18, pady=(14, 6))
        return c

    def build_main(self):
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(side="left", fill="both", expand=True, padx=28, pady=22)

        ctk.CTkLabel(main, text="Прошивка", font=("Segoe UI", 28, "bold"),
                     text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(main, text="Выберите версию iOS — iBootForge скачает её с ipsw.me и прошьёт устройство.",
                     font=("Segoe UI", 12), text_color=MUTED).pack(anchor="w", pady=(0, 14))

        # --- Модель и версия
        c1 = self.card(main, "📥  Прошивка с ipsw.me")
        r1 = ctk.CTkFrame(c1, fg_color="transparent")
        r1.pack(fill="x", padx=18)
        ctk.CTkLabel(r1, text="Модель", text_color=MUTED,
                     font=("Segoe UI", 12)).pack(side="left")
        self.model = ctk.CTkEntry(r1, width=150, placeholder_text="iPhone14,2",
                                  fg_color=PANEL_2, border_width=0, text_color=TEXT)
        self.model.pack(side="left", padx=10)
        ctk.CTkButton(r1, text="Загрузить список", width=140, height=30, corner_radius=10,
                      fg_color=PANEL_2, hover_color="#243059", text_color=TEXT,
                      command=self.load_fw).pack(side="left")
        self.signed_sw = ctk.CTkSwitch(r1, text="Только подписанные", progress_color=ACCENT,
                                       text_color=TEXT, command=self.apply_filter)
        self.signed_sw.select()
        self.signed_sw.pack(side="right")

        r2 = ctk.CTkFrame(c1, fg_color="transparent")
        r2.pack(fill="x", padx=18, pady=(10, 4))
        self.combo = ctk.CTkComboBox(r2, values=["— загрузите список —"], height=36,
                                     fg_color=PANEL_2, border_width=0,
                                     button_color=ACCENT, button_hover_color=ACCENT_2,
                                     dropdown_fg_color=PANEL_2, text_color=TEXT,
                                     state="readonly", command=lambda _: self.on_pick())
        self.combo.pack(fill="x")
        self.fw_info = ctk.CTkLabel(c1, text="", font=("Segoe UI", 11), text_color=MUTED)
        self.fw_info.pack(anchor="w", padx=18, pady=(0, 6))

        r3 = ctk.CTkFrame(c1, fg_color="transparent")
        r3.pack(fill="x", padx=18, pady=(0, 14))
        self.file_lbl = ctk.CTkLabel(r3, text="или свой файл .ipsw: не выбран",
                                     text_color=MUTED, font=("Segoe UI", 11), anchor="w")
        self.file_lbl.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(r3, text="Свой файл…", width=110, height=28, corner_radius=10,
                      fg_color=PANEL_2, hover_color="#243059", text_color=TEXT,
                      command=self.pick_file).pack(side="right")

        # --- Режим
        c2 = self.card(main, "⚙️  Режим")
        for val, title, sub in (("update", "Обновить", "Данные сохраняются (где возможно)"),
                                ("erase", "Восстановить", "Полная очистка устройства")):
            r = ctk.CTkFrame(c2, fg_color="transparent")
            r.pack(fill="x", padx=18, pady=2)
            ctk.CTkRadioButton(r, text=title, variable=self.mode, value=val,
                               fg_color=ACCENT, hover_color=ACCENT_2, text_color=TEXT,
                               font=("Segoe UI", 13)).pack(side="left")
            ctk.CTkLabel(r, text=sub, text_color=MUTED,
                         font=("Segoe UI", 11)).pack(side="left", padx=12)
        ctk.CTkLabel(c2, text="", height=6).pack()

        self.go = ctk.CTkButton(main, text="🔥  Скачать и прошить", height=50, corner_radius=14,
                                font=("Segoe UI", 16, "bold"), fg_color=ACCENT,
                                hover_color=ACCENT_2, text_color="#1A1000", command=self.start)
        self.go.pack(fill="x")
        self.status = ctk.CTkLabel(main, text="Готов", text_color=MUTED, font=("Segoe UI", 11))
        self.status.pack(anchor="w", pady=(10, 2))
        self.bar = ctk.CTkProgressBar(main, height=8, progress_color=ACCENT, fg_color=PANEL_2)
        self.bar.set(0)
        self.bar.pack(fill="x", pady=(0, 8))
        self.log = ctk.CTkTextbox(main, fg_color="#070A12", text_color="#B8C4E6",
                                  font=("Consolas", 11), corner_radius=14)
        self.log.pack(fill="both", expand=True)
        self.say("iBootForge готов. Подключите iPhone или введите модель вручную.")
        self.say("Важно: прошивка изменяет системное ПО телефона. Перед началом сделайте резервную копию.")

    # ---------------- helpers ----------------
    def say(self, msg):
        self.log.insert("end", msg + "\n")
        self.log.see("end")

    def ui(self, fn, *a):
        self.after(0, fn, *a)

    def set_device(self, ok, name, info):
        self.dot.configure(text_color=OK if ok else BAD)
        self.dev_name.configure(text=name)
        self.dev_info.configure(text=info)

    # ---------------- устройство ----------------
    def refresh_device(self):
        idev, info = tool("idevice_id"), tool("ideviceinfo")
        if not idev or not info:
            self.set_device(False, "Нет утилит", "Положите libimobiledevice в папку tools")
            return
        udid = run([idev, "-l"]).split("\n")[0].strip()
        if not udid:
            self.set_device(False, "Устройство не найдено", "Подключите iPhone по USB")
            return
        name = run([info, "-k", "DeviceName"]) or "iPhone"
        ver = run([info, "-k", "ProductVersion"])
        prod = run([info, "-k", "ProductType"])
        self.set_device(True, name, f"{prod} • iOS {ver}\n{udid[:12]}…")
        if prod and prod != self.product:
            self.product = prod
            self.model.delete(0, "end")
            self.model.insert(0, prod)
            self.load_fw()

    def auto_poll(self):
        if not self.busy:
            self.refresh_device()
        self.after(5000, self.auto_poll)

    # ---------------- ipsw.me ----------------
    def load_fw(self):
        prod = self.model.get().strip()
        if not prod:
            return
        self.fw_info.configure(text="Загрузка списка с ipsw.me…")
        threading.Thread(target=self._fetch_fw, args=(prod,), daemon=True).start()

    def _fetch_fw(self, prod):
        try:
            req = urllib.request.Request(API.format(prod),
                                         headers={"User-Agent": "iBootForge/1.1"})
            with urllib.request.urlopen(req, timeout=20) as r:
                data = json.load(r)
            fws = data.get("firmwares", [])
            fws.sort(key=lambda f: vkey(f["version"]), reverse=True)
            self.firmwares = fws
            self.ui(self.apply_filter)
            self.ui(self.say, f"ipsw.me: {len(fws)} прошивок для {prod}")
        except Exception as e:
            self.ui(self.fw_info.configure, {"text": "Не удалось получить список"})
            self.ui(self.say, f"Ошибка ipsw.me: {e}")

    def apply_filter(self):
        only = bool(self.signed_sw.get())
        items = [f for f in self.firmwares if f.get("signed") or not only]
        self.fw_map = {f"iOS {f['version']} ({f['buildid']})"
                       f"{'  ✔ подписана' if f.get('signed') else ''}": f for f in items}
        labels = list(self.fw_map) or ["— нет доступных прошивок —"]
        self.combo.configure(values=labels)
        self.combo.set(labels[0])
        self.on_pick()

    def current_fw(self):
        return self.fw_map.get(self.combo.get())

    def on_pick(self):
        f = self.current_fw()
        self.fw_info.configure(
            text=f"Размер: {human(f.get('filesize'))}" if f else "")

    def pick_file(self):
        p = filedialog.askopenfilename(filetypes=[("IPSW", "*.ipsw")])
        if p:
            self.local_ipsw = p
            self.file_lbl.configure(text="свой файл: " + os.path.basename(p), text_color=TEXT)

    # ---------------- прошивка ----------------
    def start(self):
        if self.busy:
            return
        rest = tool("idevicerestore")
        if not rest:
            return messagebox.showerror("iBootForge", "idevicerestore не найден (папка tools).")
        fw = self.current_fw()
        if not self.local_ipsw and not fw:
            return messagebox.showwarning("iBootForge", "Выберите версию iOS или свой .ipsw файл.")
        erase = self.mode.get() == "erase"
        warn = ("Все данные на устройстве будут УДАЛЕНЫ.\n\n" if erase else "") + \
               "Не отключайте iPhone во время прошивки. Продолжить?"
        if not messagebox.askyesno("Подтверждение", warn):
            return
        self.busy = True
        self.go.configure(state="disabled", text="Работаю…")
        threading.Thread(target=self.worker, args=(rest, fw, erase), daemon=True).start()

    def worker(self, rest, fw, erase):
        code = -1
        try:
            path = self.local_ipsw or self.download(fw)
            cmd = [rest] + (["-e"] if erase else []) + [path]
            self.ui(self.say, "$ " + " ".join(cmd))
            self.ui(self.status.configure, {"text": "Прошивка устройства…"})
            self.ui(self.bar.configure, {"mode": "indeterminate"})
            self.ui(self.bar.start)
            self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                         text=True, creationflags=NOWIN)
            for line in self.proc.stdout:
                self.ui(self.on_line, line.rstrip())
            code = self.proc.wait()
        except Exception as e:
            self.ui(self.say, f"Ошибка: {e}")
        self.ui(self.finish, code)

    def download(self, fw):
        os.makedirs(CACHE, exist_ok=True)
        path = os.path.join(CACHE, os.path.basename(fw["url"]))
        size = fw.get("filesize") or 0
        if os.path.exists(path) and size and os.path.getsize(path) == size:
            self.ui(self.say, "Файл уже скачан: " + path)
            return path
        self.ui(self.say, "Скачивание: " + fw["url"])
        sha, done = hashlib.sha1(), 0
        tmp = path + ".part"
        req = urllib.request.Request(fw["url"], headers={"User-Agent": "iBootForge/1.1"})
        with urllib.request.urlopen(req, timeout=30) as r, open(tmp, "wb") as out:
            total = int(r.headers.get("Content-Length") or size or 0)
            while True:
                chunk = r.read(1024 * 256)
                if not chunk:
                    break
                out.write(chunk)
                sha.update(chunk)
                done += len(chunk)
                if total:
                    self.ui(self.progress, done / total, f"Скачивание: {done / total * 100:.0f}% "
                            f"({done / 1048576:.0f} / {total / 1048576:.0f} МБ)")
        want = fw.get("sha1sum")
        if want and sha.hexdigest().lower() != want.lower():
            os.remove(tmp)
            raise RuntimeError("контрольная сумма SHA1 не совпала, файл удалён")
        os.replace(tmp, path)
        self.ui(self.say, "✔ Скачано, SHA1 проверен.")
        return path

    def progress(self, frac, text):
        self.bar.configure(mode="determinate")
        self.bar.set(frac)
        self.status.configure(text=text)

    def on_line(self, line):
        self.say(line)
        if "%" in line:
            try:
                pct = float(line.split("%")[0].split()[-1])
                self.bar.stop()
                self.progress(min(pct / 100, 1), f"Прошивка: {pct:.0f}%")
            except ValueError:
                pass

    def finish(self, code):
        self.proc, self.busy = None, False
        self.bar.stop()
        self.bar.configure(mode="determinate")
        self.bar.set(1 if code == 0 else 0)
        self.go.configure(state="normal", text="🔥  Скачать и прошить")
        ok = code == 0
        self.status.configure(text="Готово!" if ok else f"Ошибка (код {code})",
                              text_color=OK if ok else BAD)
        self.say("✔ Готово! Устройство перезагружается." if ok else f"✖ Завершено с кодом {code}.")


if __name__ == "__main__":
    App().mainloop()
