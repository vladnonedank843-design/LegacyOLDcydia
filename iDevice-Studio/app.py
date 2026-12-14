import sys, os, time
for _n, _m in (("stdin", "r"), ("stdout", "w"), ("stderr", "w")):
    if getattr(sys, _n) is None:
        setattr(sys, _n, open(os.devnull, _m))
    if getattr(sys, "__%s__" % _n) is None:
        setattr(sys, "__%s__" % _n, getattr(sys, _n))
from pathlib import Path
from PySide6.QtCore import Qt, QThread, Signal, QTimer, QRectF, QSettings
from PySide6.QtGui import QIcon, QPainter, QColor, QLinearGradient, QPen, QBrush, QPixmap, QImage
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QFrame, QStackedWidget, QGridLayout, QMessageBox, QFileDialog, QProgressBar, QTableWidget,
    QTableWidgetItem, QHeaderView, QScrollArea, QLineEdit, QPlainTextEdit, QCheckBox, QGraphicsDropShadowEffect,
    QAbstractItemView, QSizePolicy)

import i18n
from i18n import T, NAMES
import backend
from models_db import design
from theme import qss

APP = "iDevice Studio"


def res(name):
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    return str(base / "assets" / name)


class Task(QThread):
    done = Signal(object)
    failed = Signal(str)
    progress = Signal(int)
    line = Signal(str)

    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def run(self):
        try:
            self.done.emit(self.fn(self))
        except Exception as e:
            self.failed.emit(str(e) or e.__class__.__name__)


class MirrorThread(QThread):
    frame = Signal(bytes)
    failed = Signal(str)

    def __init__(self, udid):
        super().__init__()
        self.udid = udid
        self.on = True

    def run(self):
        try:
            s = backend.Screenshotter(self.udid)
            while self.on:
                self.frame.emit(bytes(s.grab()))
                time.sleep(0.25)
        except Exception as e:
            self.failed.emit(str(e) or e.__class__.__name__)


class PhoneView(QWidget):
    RATIO = {"ipad_home": 0.74, "ipad_full": 0.72, "phone_old": 0.55, "phone_home": 0.5,
             "phone_notch": 0.49, "phone_island": 0.49, "ipod": 0.5}

    def __init__(self):
        super().__init__()
        self.kind = "phone_notch"
        self.setMinimumSize(190, 330)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

    def set_ident(self, ident):
        self.kind = design(ident) if ident else "phone_notch"
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        k = self.kind
        r = self.RATIO.get(k, 0.49)
        bh = min(h - 24, (w - 20) / r)
        bw = bh * r
        x, y = (w - bw) / 2, (h - bh) / 2
        ipad = k.startswith("ipad")
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, 40))
        p.drawEllipse(QRectF(x + bw * 0.08, y + bh - 4, bw * 0.84, 14))
        body = QRectF(x, y, bw, bh)
        g = QLinearGradient(x, y, x + bw, y + bh)
        g.setColorAt(0, QColor("#59667A")); g.setColorAt(0.5, QColor("#2A3444")); g.setColorAt(1, QColor("#161D29"))
        p.setBrush(QBrush(g))
        rad = bw * (0.09 if ipad else 0.17)
        p.drawRoundedRect(body, rad, rad)
        home = k in ("phone_home", "phone_old", "ipad_home", "ipod")
        mx = bw * 0.045
        mt = bh * (0.12 if k == "phone_home" else 0.14 if k == "phone_old" else 0.06 if ipad else 0.04)
        mb = bh * (0.16 if k in ("phone_home", "ipod") else 0.14 if k == "phone_old" else 0.06 if ipad else 0.04)
        if not home:
            mt = mb = bw * 0.045
        scr = QRectF(x + mx, y + mt, bw - 2 * mx, bh - mt - mb)
        sg = QLinearGradient(scr.topLeft(), scr.bottomRight())
        sg.setColorAt(0, QColor("#7FD6FF")); sg.setColorAt(0.55, QColor("#2F8CF0")); sg.setColorAt(1, QColor("#5B3FD0"))
        p.setBrush(QBrush(sg))
        sr = rad * 0.7 if not home else (bw * 0.03)
        p.drawRoundedRect(scr, sr, sr)
        gloss = QLinearGradient(scr.topLeft(), scr.bottomRight())
        gloss.setColorAt(0, QColor(255, 255, 255, 90)); gloss.setColorAt(0.5, QColor(255, 255, 255, 0))
        p.setBrush(QBrush(gloss))
        p.drawRoundedRect(scr, sr, sr)
        p.setBrush(QColor("#0B0F16"))
        if k == "phone_notch":
            p.drawRoundedRect(QRectF(scr.center().x() - bw * 0.2, scr.top(), bw * 0.4, bh * 0.035), 7, 7)
        elif k == "phone_island":
            p.drawRoundedRect(QRectF(scr.center().x() - bw * 0.14, scr.top() + bh * 0.014, bw * 0.28, bh * 0.026), 8, 8)
        elif ipad and k == "ipad_full":
            p.drawEllipse(QRectF(scr.center().x() - 3, y + mt / 2 - 3, 6, 6))
        if k in ("phone_home", "phone_old", "ipod"):
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor("#8896AB"), 2))
            d = bw * 0.14
            cy = scr.bottom() + (bh - mt - scr.height()) / 2 + 0
            p.drawEllipse(QRectF(x + bw / 2 - d / 2, scr.bottom() + (mb - d) / 2, d, d))
            p.setPen(QPen(QColor("#0B0F16"), 3))
            p.drawLine(int(x + bw * 0.4), int(y + mt * 0.45), int(x + bw * 0.6), int(y + mt * 0.45))
        elif k == "ipad_home":
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor("#8896AB"), 2))
            d = bw * 0.07
            p.drawEllipse(QRectF(x + bw / 2 - d / 2, scr.bottom() + (mb - d) / 2, d, d))


class Card(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("card")
        sh = QGraphicsDropShadowEffect(self)
        sh.setBlurRadius(18); sh.setOffset(0, 3); sh.setColor(QColor(10, 40, 90, 35))
        self.setGraphicsEffect(sh)


class InfoTile(Card):
    def __init__(self, key, val):
        super().__init__()
        l = QVBoxLayout(self)
        l.setContentsMargins(16, 12, 16, 12); l.setSpacing(2)
        k = QLabel(key); k.setObjectName("key")
        v = QLabel(val); v.setObjectName("val"); v.setWordWrap(True)
        v.setTextInteractionFlags(Qt.TextSelectableByMouse)
        l.addWidget(k); l.addWidget(v)


def ask(parent, text):
    b = QMessageBox(parent)
    b.setWindowTitle(APP); b.setText(text)
    b.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
    return b.exec() == QMessageBox.Yes


def page_wrap(title, sub=None):
    page = QWidget(); page.setObjectName("page")
    lay = QVBoxLayout(page); lay.setContentsMargins(30, 26, 30, 24); lay.setSpacing(14)
    h = QLabel(title); h.setObjectName("h1"); lay.addWidget(h)
    if sub:
        s = QLabel(sub); s.setObjectName("muted"); s.setWordWrap(True); lay.addWidget(s)
    return page, lay


class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.cfg = QSettings("iDeviceStudio", "iDeviceStudio")
        i18n.set_lang(self.cfg.value("lang", "en"))
        self.dark = self.cfg.value("dark", "false") == "true"
        self.idx = 0
        self.info = None
        self.udids = []
        self.loading = False
        self.driver_ok = True
        self.status = "none"
        self.last_error = ""
        self.tasks = set()
        self.mirror = None
        self.fws = []
        self.fw_path = None
        self.setWindowTitle(APP)
        self.setWindowIcon(QIcon(res("iDeviceStudio.ico")))
        self.resize(1120, 740)
        self.setMinimumSize(980, 660)
        self.build()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(3000)
        QTimer.singleShot(300, self.poll)

    # ---------- infrastructure ----------
    def run(self, fn, done=None, failed=None, progress=None, line=None):
        t = Task(fn)
        self.tasks.add(t)
        if done: t.done.connect(done)
        if failed: t.failed.connect(failed)
        if progress: t.progress.connect(progress)
        if line: t.line.connect(line)
        t.finished.connect(lambda: self.tasks.discard(t))
        t.start()
        return t

    def msg(self, text, title=None):
        QMessageBox.information(self, title or APP, text)

    def apply_theme(self):
        QApplication.instance().setStyleSheet(qss(self.dark))

    # ---------- UI build ----------
    def build(self):
        self.stop_mirror()
        self.apply_theme()
        root = QWidget(); root.setObjectName("root")
        h = QHBoxLayout(root); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(0)
        side = QFrame(); side.setObjectName("side"); side.setFixedWidth(250)
        sl = QVBoxLayout(side); sl.setContentsMargins(16, 22, 16, 18); sl.setSpacing(6)
        top = QHBoxLayout()
        logo = QLabel(); logo.setPixmap(QPixmap(res("iDeviceStudio.png")).scaled(46, 46, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        col = QVBoxLayout(); col.setSpacing(0)
        b = QLabel(APP); b.setObjectName("brand")
        s = QLabel(T("sub")); s.setObjectName("sub")
        col.addWidget(b); col.addWidget(s)
        top.addWidget(logo); top.addSpacing(8); top.addLayout(col); top.addStretch()
        sl.addLayout(top); sl.addSpacing(18)
        self.navs = []
        for i, key in enumerate(("nav_device", "nav_flash", "nav_mirror", "nav_ipa", "nav_dfu", "nav_settings")):
            btn = QPushButton(T(key)); btn.setObjectName("nav"); btn.setCheckable(True)
            btn.clicked.connect(lambda _, n=i: self.goto(n))
            sl.addWidget(btn); self.navs.append(btn)
        sl.addStretch()
        self.side_status = QLabel(); self.side_status.setObjectName("sub"); self.side_status.setWordWrap(True)
        sl.addWidget(self.side_status)
        h.addWidget(side)
        self.stack = QStackedWidget()
        for mk in (self.pg_device, self.pg_flash, self.pg_mirror, self.pg_ipa, self.pg_dfu, self.pg_settings):
            self.stack.addWidget(mk())
        h.addWidget(self.stack, 1)
        self.setCentralWidget(root)
        self.goto(self.idx)
        self.refresh_device_view()

    def goto(self, i):
        self.idx = i
        self.stack.setCurrentIndex(i)
        for n, b in enumerate(self.navs):
            b.setChecked(n == i)

    # ---------- pages ----------
    def pg_device(self):
        page, lay = page_wrap(T("nav_device"))
        self.banner = QLabel(); self.banner.setObjectName("warn"); self.banner.setWordWrap(True)
        lay.addWidget(self.banner)
        self.dev_area = QScrollArea(); self.dev_area.setWidgetResizable(True)
        self.dev_host = QWidget(); self.dev_lay = QVBoxLayout(self.dev_host)
        self.dev_lay.setContentsMargins(0, 0, 6, 0); self.dev_lay.setSpacing(14)
        self.dev_area.setWidget(self.dev_host)
        lay.addWidget(self.dev_area, 1)
        return page

    def refresh_device_view(self):
        if not hasattr(self, "dev_lay"):
            return
        while self.dev_lay.count():
            it = self.dev_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        i = self.info
        if not self.driver_ok:
            self.banner.setText(T("driver") + ("\n" + self.last_error if self.last_error else ""))
        else:
            self.banner.setText("")
        hero = Card(); hl = QHBoxLayout(hero); hl.setContentsMargins(24, 20, 24, 20); hl.setSpacing(28)
        pv = PhoneView(); pv.set_ident(i["tech"] if i else None)
        if not i:
            pv.setEnabled(False)
        hl.addWidget(pv)
        right = QVBoxLayout(); right.setSpacing(8)
        if i:
            t = QLabel(i["official"]); t.setObjectName("h1")
            sub = QLabel("%s  |  iOS %s" % (i["tech"], i["ios"] or "?")); sub.setObjectName("muted")
            right.addWidget(t); right.addWidget(sub); right.addSpacing(10)
            if i["level"] is not None:
                right.addWidget(self.bar(T("bat_level"), i["level"], "%d%%" % i["level"] + (" - " + T("charging") if i["charging"] else "")))
            if i["total_bytes"] and i["free_bytes"]:
                used = int((i["total_bytes"] - i["free_bytes"]) * 100 / i["total_bytes"])
                right.addWidget(self.bar(T("storage"), used, "%s  |  %s: %s" % (i["total"], T("free"), i["free"])))
            right.addSpacing(8)
            row = QHBoxLayout()
            for key, act in (("reboot", "reboot"), ("shutdown", "shutdown"), ("recovery", "recovery")):
                bt = QPushButton(T(key)); bt.clicked.connect(lambda _, a=act: self.power(a)); row.addWidget(bt)
            rb = QPushButton(T("refresh")); rb.setObjectName("primary"); rb.clicked.connect(self.force_reload); row.addWidget(rb)
            row.addStretch()
            right.addLayout(row)
        else:
            t = QLabel(T("no_dev")); t.setObjectName("h1")
            sub = QLabel(T("reading") if self.status == "reading" else T("trust") if self.status == "trust" else T("no_dev_hint"))
            if self.last_error and self.status == "trust":
                sub.setText(sub.text() + "\n\n" + self.last_error)
            sub.setObjectName("muted"); sub.setWordWrap(True)
            sub.setTextInteractionFlags(Qt.TextSelectableByMouse)
            right.addWidget(t); right.addWidget(sub)
            rb = QPushButton(T("refresh")); rb.setObjectName("primary"); rb.clicked.connect(self.force_reload)
            right.addSpacing(10); right.addWidget(rb, 0, Qt.AlignLeft)
        right.addStretch()
        hl.addLayout(right, 1)
        self.dev_lay.addWidget(hero)
        if i:
            na = T("na")
            def v(x): return str(x) if x not in (None, "") else na
            hl_ = "%d%%" % i["health"] if i["health"] is not None else na
            tiles = [("official", i["official"]), ("tech", i["tech"]), ("ios", v(i["ios"])), ("build", v(i["build"])),
                     ("serial", v(i["serial"])), ("imei", v(i["imei"])), ("meid", v(i["meid"])), ("chip", v(i["chip"])),
                     ("ram", v(i["ram"])), ("storage", v(i["total"])), ("free", v(i["free"])), ("bat_level", "%s%%" % i["level"] if i["level"] is not None else na),
                     ("bat_health", hl_), ("cycles", v(i["cycles"])), ("udid", v(i["udid"]))]
            g = QGridLayout(); g.setSpacing(12)
            for n, (k, val) in enumerate(tiles):
                g.addWidget(InfoTile(T(k), val), n // 3, n % 3)
            for c in range(3): g.setColumnStretch(c, 1)
            self.dev_lay.addLayout(g)
        self.dev_lay.addStretch()
        self.side_status.setText((T("connected") + ": " + i["official"]) if i else T("no_dev"))

    def bar(self, title, pct, text):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(0, 0, 0, 0); l.setSpacing(4)
        r = QHBoxLayout(); a = QLabel(title); a.setObjectName("key"); b = QLabel(text); b.setObjectName("val")
        r.addWidget(a); r.addStretch(); r.addWidget(b)
        pb = QProgressBar(); pb.setRange(0, 100); pb.setValue(max(0, min(100, pct))); pb.setTextVisible(False)
        l.addLayout(r); l.addWidget(pb)
        return w

    def pg_flash(self):
        page, lay = page_wrap(T("flash_title"), T("flash_hint"))
        row = QHBoxLayout()
        self.ident = QLineEdit(); self.ident.setPlaceholderText("iPhone10,3"); self.ident.setText(self.info["tech"] if self.info else "")
        lb = QPushButton(T("load")); lb.setObjectName("primary"); lb.clicked.connect(self.load_fw)
        lbl = QLabel(T("identifier")); lbl.setObjectName("muted")
        row.addWidget(lbl); row.addWidget(self.ident, 1); row.addWidget(lb)
        lay.addLayout(row)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([T("version"), T("build"), T("size"), T("signed")])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setShowGrid(False)
        lay.addWidget(self.table, 1)
        self.rec = QLabel(""); self.rec.setObjectName("warn")
        lay.addWidget(self.rec)
        self.fw_bar = QProgressBar(); self.fw_bar.setRange(0, 100); self.fw_bar.setTextVisible(False)
        lay.addWidget(self.fw_bar)
        self.fw_log = QPlainTextEdit(); self.fw_log.setReadOnly(True); self.fw_log.setMaximumHeight(110)
        lay.addWidget(self.fw_log)
        r2 = QHBoxLayout()
        self.erase = QCheckBox(T("erase")); self.erase.setChecked(True)
        self.dl_btn = QPushButton(T("download")); self.dl_btn.clicked.connect(self.dl_fw)
        self.fl_btn = QPushButton(T("flash")); self.fl_btn.setObjectName("primary"); self.fl_btn.clicked.connect(self.flash_fw)
        r2.addWidget(self.erase); r2.addStretch(); r2.addWidget(self.dl_btn); r2.addWidget(self.fl_btn)
        lay.addLayout(r2)
        self.fill_table()
        self.select_best()
        return page

    def select_best(self):
        if not self.fws:
            self.rec.setText(""); return
        n = next((i for i, f in enumerate(self.fws) if f.get("signed")), 0)
        self.table.selectRow(n)
        f = self.fws[n]
        self.rec.setText(T("recommended", v=f.get("version", "?"), s=T("rec_signed") if f.get("signed") else T("rec_unsigned")))

    def fill_table(self):
        self.table.setRowCount(len(self.fws))
        for n, f in enumerate(self.fws):
            size = "%.2f GB" % (f.get("filesize", 0) / 1e9) if f.get("filesize") else "-"
            vals = [f.get("version", ""), f.get("buildid", ""), size, T("yes") if f.get("signed") else T("no")]
            for c, x in enumerate(vals):
                self.table.setItem(n, c, QTableWidgetItem(str(x)))

    def load_fw(self):
        ident = self.ident.text().strip()
        if not ident:
            return self.msg(T("need_dev"))
        self.fw_log.setPlainText(T("loading"))
        def ok(r):
            try:
                self.fws = r; self.fill_table(); self.fw_log.setPlainText(""); self.select_best()
            except RuntimeError:
                pass
        def bad(e):
            try:
                self.fw_log.setPlainText(T("error") + ": " + e)
            except RuntimeError:
                pass
        self.run(lambda t: backend.fetch_firmwares(ident), ok, bad)

    def sel_fw(self):
        r = self.table.currentRow()
        if r < 0 or r >= len(self.fws):
            self.msg(T("pick_fw")); return None
        return self.fws[r]

    def dl_fw(self, then=None):
        f = self.sel_fw()
        if not f: return
        self.fw_bar.setValue(0); self.fw_log.setPlainText(T("loading"))
        def ok(p):
            self.fw_path = p
            self.fw_log.appendPlainText(T("downloaded", p=p))
            if callable(then): then(p)
        self.run(lambda t: backend.download_file(f["url"], t.progress.emit), ok,
                 lambda e: self.fw_log.setPlainText(T("error") + ": " + e), self.fw_bar.setValue)

    def flash_fw(self):
        f = self.sel_fw()
        if not f: return
        tool = backend.find_restore_tool()
        if not ask(self, T("flash_warn")): return
        def go(path):
            self.fw_log.appendPlainText("idevicerestore ...")
            self.run(lambda t: backend.run_restore(tool, path, self.erase.isChecked(), t.line.emit),
                     lambda rc: self.fw_log.appendPlainText("%s (%s)" % (T("done"), rc)),
                     lambda e: self.fw_log.appendPlainText(T("error") + ": " + e), None, self.fw_log.appendPlainText)
        self.dl_fw(go)

    def pg_mirror(self):
        page, lay = page_wrap(T("mirror_title"))
        self.screen = QLabel(T("mirror_idle")); self.screen.setObjectName("screen"); self.screen.setAlignment(Qt.AlignCenter)
        self.screen.setMinimumHeight(420)
        lay.addWidget(self.screen, 1)
        r = QHBoxLayout()
        self.m_btn = QPushButton(T("mirror_start")); self.m_btn.setObjectName("primary"); self.m_btn.clicked.connect(self.toggle_mirror)
        r.addStretch(); r.addWidget(self.m_btn); r.addStretch()
        lay.addLayout(r)
        return page

    def toggle_mirror(self):
        if self.mirror:
            self.stop_mirror(); return
        if not self.info:
            return self.msg(T("need_dev"))
        major = int((self.info["ios"] or "0").split(".")[0])
        if major >= 16:
            return self.msg(T("mirror_old", v=self.info["ios"]))
        self.mirror = MirrorThread(self.info["udid"])
        self.mirror.frame.connect(self.on_frame)
        self.mirror.failed.connect(self.on_mirror_fail)
        self.mirror.start()
        self.m_btn.setText(T("mirror_stop"))

    def on_frame(self, data):
        img = QImage.fromData(data)
        if not img.isNull():
            pm = QPixmap.fromImage(img).scaled(self.screen.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.screen.setPixmap(pm)

    def on_mirror_fail(self, e):
        self.stop_mirror()
        self.screen.setText(T("mirror_fail", e=e))

    def stop_mirror(self):
        m = getattr(self, "mirror", None)
        if m:
            m.on = False
            m.wait(1500)
        self.mirror = None
        if hasattr(self, "m_btn"):
            try:
                self.m_btn.setText(T("mirror_start"))
                self.screen.clear(); self.screen.setText(T("mirror_idle"))
            except RuntimeError:
                pass

    def pg_ipa(self):
        page, lay = page_wrap(T("ipa_title"), T("ipa_hint"))
        c = Card(); cl = QVBoxLayout(c); cl.setContentsMargins(22, 20, 22, 20); cl.setSpacing(12)
        self.ipa_path = QLineEdit(); self.ipa_path.setReadOnly(True)
        pick = QPushButton(T("choose")); pick.clicked.connect(self.pick_ipa)
        r = QHBoxLayout(); r.addWidget(self.ipa_path, 1); r.addWidget(pick)
        self.ipa_btn = QPushButton(T("install")); self.ipa_btn.setObjectName("primary"); self.ipa_btn.clicked.connect(self.do_ipa)
        self.ipa_bar = QProgressBar(); self.ipa_bar.setRange(0, 1); self.ipa_bar.setTextVisible(False)
        self.ipa_msg = QLabel(""); self.ipa_msg.setWordWrap(True); self.ipa_msg.setObjectName("muted")
        cl.addLayout(r); cl.addWidget(self.ipa_btn, 0, Qt.AlignLeft); cl.addWidget(self.ipa_bar); cl.addWidget(self.ipa_msg)
        lay.addWidget(c); lay.addStretch()
        return page

    def pick_ipa(self):
        p, _ = QFileDialog.getOpenFileName(self, T("choose"), "", "IPA (*.ipa)")
        if p: self.ipa_path.setText(p)

    def do_ipa(self):
        if not self.info: return self.msg(T("need_dev"))
        p = self.ipa_path.text()
        if not p: return self.pick_ipa()
        self.ipa_bar.setRange(0, 0); self.ipa_msg.setText(T("installing")); self.ipa_btn.setEnabled(False)
        def fin(text):
            self.ipa_bar.setRange(0, 1); self.ipa_msg.setText(text); self.ipa_btn.setEnabled(True)
        self.run(lambda t: backend.install_ipa(self.info["udid"], p), lambda _: fin(T("installed")),
                 lambda e: fin(T("error") + ": " + e))

    def pg_dfu(self):
        page, lay = page_wrap(T("dfu_title"), T("dfu_note"))
        for a, b in (("dfu_a_t", "dfu_a"), ("dfu_b_t", "dfu_b"), ("dfu_c_t", "dfu_c")):
            c = Card(); cl = QVBoxLayout(c); cl.setContentsMargins(22, 16, 22, 16); cl.setSpacing(6)
            t = QLabel(T(a)); t.setObjectName("h2")
            body = QLabel(T(b)); body.setWordWrap(True)
            cl.addWidget(t); cl.addWidget(body)
            lay.addWidget(c)
        lay.addStretch()
        return page

    def pg_settings(self):
        page, lay = page_wrap(T("set_title"), T("req"))
        c = Card(); g = QGridLayout(c); g.setContentsMargins(22, 20, 22, 20); g.setVerticalSpacing(14)
        th = QComboBox(); th.addItems([T("light"), T("dark")]); th.setCurrentIndex(1 if self.dark else 0)
        th.currentIndexChanged.connect(self.set_theme)
        lg = QComboBox()
        for code, nm in NAMES.items(): lg.addItem(nm, code)
        lg.setCurrentIndex(list(NAMES).index(i18n.LANG))
        lg.currentIndexChanged.connect(lambda n: self.set_lang(lg.itemData(n)))
        g.addWidget(QLabel(T("theme")), 0, 0); g.addWidget(th, 0, 1)
        g.addWidget(QLabel(T("language")), 1, 0); g.addWidget(lg, 1, 1)
        g.setColumnStretch(1, 1)
        lay.addWidget(c); lay.addStretch()
        return page

    def set_theme(self, n):
        self.dark = n == 1
        self.cfg.setValue("dark", "true" if self.dark else "false")
        self.apply_theme()

    def set_lang(self, code):
        i18n.set_lang(code)
        self.cfg.setValue("lang", code)
        QTimer.singleShot(0, self.build)

    # ---------- device logic ----------
    def poll(self):
        if self.loading:
            return
        def ok(ids):
            was_bad = not self.driver_ok
            self.driver_ok = True
            self.last_error = ""
            if was_bad:
                self.refresh_device_view()
            if ids != self.udids:
                self.udids = ids
                self.info = None
            if not ids:
                if self.info or self.status != "none":
                    self.info = None; self.status = "none"; self.refresh_device_view()
                elif not self.driver_ok:
                    self.refresh_device_view()
                return
            if self.info is None:
                self.read(ids[0])
        def bad(e):
            if self.driver_ok or self.info or e != self.last_error:
                self.last_error = e
                self.driver_ok = False; self.info = None; self.udids = []
                self.refresh_device_view()
        self.run(lambda t: backend.list_udids(), ok, bad)

    def read(self, udid):
        self.loading = True
        self.status = "reading"
        self.refresh_device_view()
        def ok(info):
            self.loading = False; self.info = info; self.status = "ok"
            self.refresh_device_view()
            try:
                self.fws = []
                self.ident.setText(info["tech"])
                self.load_fw()
            except RuntimeError:
                pass
        def bad(e):
            self.loading = False; self.status = "trust"; self.last_error = e; self.refresh_device_view()
        self.run(lambda t: backend.read_info(udid), ok, bad)

    def force_reload(self):
        self.info = None
        self.status = "none"
        self.poll()

    def power(self, action):
        if not self.info: return
        if not ask(self, T("confirm")): return
        self.run(lambda t: backend.power_action(self.info["udid"], action),
                 lambda _: self.msg(T("done")), lambda e: self.msg(e, T("error")))

    def closeEvent(self, e):
        self.stop_mirror()
        super().closeEvent(e)


def ensure_admin():
    if os.name != "nt" or os.environ.get("IDS_NO_ELEVATE"):
        return
    import ctypes
    try:
        if ctypes.windll.shell32.IsUserAnAdmin():
            return
        if getattr(sys, "frozen", False):
            exe, args = sys.executable, sys.argv[1:]
        else:
            exe, args = sys.executable, [os.path.abspath(sys.argv[0])] + sys.argv[1:]
        params = " ".join('"%s"' % x for x in args)
        if ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 1) > 32:
            sys.exit(0)
    except Exception:
        pass


if __name__ == "__main__":
    ensure_admin()
    backend.setup_libusb()
    app = QApplication(sys.argv)
    app.setApplicationName(APP)
    w = Main()
    w.show()
    sys.exit(app.exec())
