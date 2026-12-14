import json, os, shutil, subprocess, sys, urllib.request, urllib.parse
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QFrame, QStackedWidget, QListWidget, QListWidgetItem,
    QGridLayout, QMessageBox, QFileDialog, QProgressBar, QTableWidget,
    QTableWidgetItem, QHeaderView
)

APP_NAME = "iDevice Studio"
API = "https://api.ipsw.me/v4/device/"

TEXT = {
 "en": {"home":"Home","device":"About Device","firmware":"Firmware","mirror":"Screen Mirror",
        "actions":"Actions","ipa":"Sideload IPA","dfu":"DFU Guide","settings":"Settings","about":"About",
        "welcome":"Manage, restore and explore your Apple devices.",
        "connected":"Device connected","disconnected":"No device detected",
        "refresh":"Refresh devices","restart":"Restart","shutdown":"Shut Down","recovery":"Enter Recovery",
        "dfu":"DFU instructions","mirror_btn":"Start Screen Mirror","install":"Install IPA",
        "load_fw":"Load firmware list","download":"Download selected IPSW","restore":"Start Restore",
        "select_ipa":"Choose IPA file","language":"Language","theme":"Theme","light":"Light","dark":"Dark",
        "requirements":"For full functionality, install iTunes / Apple Devices and Apple device drivers.",
        "not_supported":"This feature needs a compatible Apple device service that is not available on this PC.",
        "mirror_old":"Screen mirroring is shown for iOS 6–15 only. iOS 16 and newer are not supported by this app build.",
        "empty":"Connect an iPhone or iPad, unlock it, and tap Trust on the device.",
        "guide":"DFU mode is entered using the buttons on the device. The exact sequence depends on the model. Follow Apple's model-specific instructions.",
        "restore_warn":"Restoring firmware can erase data or make a device unusable if the wrong firmware is selected. Back up first. Continue?",
        "no_device":"Connect and trust an iPhone or iPad first.",
        "ready":"Ready","storage":"Storage","battery":"Battery","health":"Battery health",
        "model":"Marketing name","product":"Technical model","ios":"iOS version","serial":"Serial number",
        "imei":"IMEI","meid":"MEID","chip":"Processor","ram":"RAM","capacity":"Capacity",
        "available":"Available storage","build":"Build","status":"Status","signed":"Signed",
        "yes":"Yes","no":"No","choose":"Choose device","select_fw":"Select firmware"},
 "ru": {"home":"Главная","device":"Об устройстве","firmware":"Прошивка","mirror":"Трансляция экрана",
        "actions":"Действия","ipa":"Установка IPA","dfu":"Инструкция DFU","settings":"Настройки","about":"О программе",
        "welcome":"Управление, восстановление и информация об устройствах Apple.",
        "connected":"Устройство подключено","disconnected":"Устройство не обнаружено",
        "refresh":"Обновить список","restart":"Перезагрузить","shutdown":"Выключить","recovery":"В Recovery",
        "dfu":"Инструкция DFU","mirror_btn":"Запустить трансляцию","install":"Установить IPA",
        "load_fw":"Загрузить список прошивок","download":"Скачать выбранную IPSW","restore":"Начать восстановление",
        "select_ipa":"Выбрать IPA-файл","language":"Язык","theme":"Тема","light":"Светлая","dark":"Тёмная",
        "requirements":"Для полной работы установите iTunes / Apple Devices и драйверы Apple.",
        "not_supported":"Для этой функции нужна совместимая служба Apple, которой нет на этом ПК.",
        "mirror_old":"Трансляция предусмотрена только для iOS 6–15. iOS 16 и новее в этой сборке не поддерживаются.",
        "empty":"Подключите iPhone или iPad, разблокируйте его и нажмите «Доверять».",
        "guide":"Режим DFU включается кнопками устройства. Последовательность зависит от модели. Используйте инструкцию Apple для вашей модели.",
        "restore_warn":"Восстановление может удалить данные или повредить работу устройства при выборе неверной прошивки. Сначала сделайте резервную копию. Продолжить?",
        "no_device":"Сначала подключите и подтвердите доверие iPhone или iPad.",
        "ready":"Готово","storage":"Память","battery":"Заряд","health":"Состояние АКБ",
        "model":"Название","product":"Техническая модель","ios":"Версия iOS","serial":"Серийный номер",
        "imei":"IMEI","meid":"MEID","chip":"Процессор","ram":"ОЗУ","capacity":"Объём памяти",
        "available":"Свободно","build":"Сборка","status":"Статус","signed":"Подписывается",
        "yes":"Да","no":"Нет","choose":"Выберите устройство","select_fw":"Выберите прошивку"},
 "uk": {"home":"Головна","device":"Про пристрій","firmware":"Прошивка","mirror":"Трансляція екрана",
        "actions":"Дії","ipa":"Встановити IPA","dfu":"Інструкція DFU","settings":"Налаштування","about":"Про програму",
        "welcome":"Керуйте пристроями Apple, відновлюйте їх та переглядайте інформацію.",
        "connected":"Пристрій підключено","disconnected":"Пристрій не знайдено",
        "refresh":"Оновити список","restart":"Перезавантажити","shutdown":"Вимкнути","recovery":"У Recovery",
        "dfu":"Інструкція DFU","mirror_btn":"Почати трансляцію","install":"Встановити IPA",
        "load_fw":"Завантажити список прошивок","download":"Завантажити вибрану IPSW","restore":"Почати відновлення",
        "select_ipa":"Вибрати файл IPA","language":"Мова","theme":"Тема","light":"Світла","dark":"Темна",
        "requirements":"Для повної роботи встановіть iTunes / Apple Devices та драйвери Apple.",
        "not_supported":"Для цієї функції потрібна сумісна служба Apple, якої немає на цьому ПК.",
        "mirror_old":"Трансляція доступна лише для iOS 6–15. iOS 16 і новіші не підтримуються цією збіркою.",
        "empty":"Підключіть iPhone або iPad, розблокуйте його та натисніть «Довіряти».",
        "guide":"Режим DFU вмикається кнопками пристрою. Послідовність залежить від моделі. Скористайтеся інструкцією Apple для вашої моделі.",
        "restore_warn":"Відновлення може стерти дані або пошкодити пристрій, якщо вибрати неправильну прошивку. Спочатку створіть резервну копію. Продовжити?",
        "no_device":"Спочатку підключіть iPhone або iPad і підтвердьте довіру.",
        "ready":"Готово","storage":"Пам’ять","battery":"Заряд","health":"Стан АКБ",
        "model":"Назва","product":"Технічна модель","ios":"Версія iOS","serial":"Серійний номер",
        "imei":"IMEI","meid":"MEID","chip":"Процесор","ram":"ОЗП","capacity":"Обсяг пам’яті",
        "available":"Вільно","build":"Збірка","status":"Статус","signed":"Підписується",
        "yes":"Так","no":"Ні","choose":"Виберіть пристрій","select_fw":"Виберіть прошивку"},
 "es": {"home":"Inicio","device":"Acerca del dispositivo","firmware":"Firmware","mirror":"Duplicar pantalla",
        "actions":"Acciones","ipa":"Instalar IPA","dfu":"Guía DFU","settings":"Ajustes","about":"Acerca de",
        "welcome":"Administra, restaura y consulta tus dispositivos Apple.",
        "connected":"Dispositivo conectado","disconnected":"No se detectó ningún dispositivo",
        "refresh":"Actualizar dispositivos","restart":"Reiniciar","shutdown":"Apagar","recovery":"Entrar en Recovery",
        "dfu":"Guía DFU","mirror_btn":"Iniciar duplicación","install":"Instalar IPA",
        "load_fw":"Cargar lista de firmware","download":"Descargar IPSW seleccionado","restore":"Iniciar restauración",
        "select_ipa":"Elegir archivo IPA","language":"Idioma","theme":"Tema","light":"Claro","dark":"Oscuro",
        "requirements":"Para todas las funciones, instala iTunes / Apple Devices y los controladores de Apple.",
        "not_supported":"Esta función necesita un servicio Apple compatible que no está disponible en este PC.",
        "mirror_old":"La duplicación se limita a iOS 6–15. iOS 16 y posteriores no son compatibles en esta versión.",
        "empty":"Conecta un iPhone o iPad, desbloquéalo y pulsa Confiar.",
        "guide":"El modo DFU se activa con los botones del dispositivo. La secuencia depende del modelo. Consulta las instrucciones de Apple.",
        "restore_warn":"La restauración puede borrar datos o dejar el dispositivo inutilizable si eliges un firmware incorrecto. Haz una copia primero. ¿Continuar?",
        "no_device":"Conecta y confirma la confianza del iPhone o iPad primero.",
        "ready":"Listo","storage":"Almacenamiento","battery":"Batería","health":"Salud de batería",
        "model":"Nombre comercial","product":"Modelo técnico","ios":"Versión de iOS","serial":"Número de serie",
        "imei":"IMEI","meid":"MEID","chip":"Procesador","ram":"RAM","capacity":"Capacidad",
        "available":"Disponible","build":"Compilación","status":"Estado","signed":"Firmado",
        "yes":"Sí","no":"No","choose":"Seleccionar dispositivo","select_fw":"Seleccionar firmware"}
}

MARKETING = {
 "iPhone3,1":"iPhone 4","iPhone3,2":"iPhone 4","iPhone3,3":"iPhone 4",
 "iPhone4,1":"iPhone 4S","iPhone5,1":"iPhone 5","iPhone5,2":"iPhone 5",
 "iPhone5,3":"iPhone 5c","iPhone5,4":"iPhone 5c","iPhone6,1":"iPhone 5s","iPhone6,2":"iPhone 5s",
 "iPhone7,2":"iPhone 6","iPhone7,1":"iPhone 6 Plus","iPhone8,1":"iPhone 6s",
 "iPhone8,2":"iPhone 6s Plus","iPhone8,4":"iPhone SE (1st generation)",
 "iPhone9,1":"iPhone 7","iPhone9,3":"iPhone 7","iPhone9,2":"iPhone 7 Plus","iPhone9,4":"iPhone 7 Plus",
 "iPhone10,1":"iPhone 8","iPhone10,4":"iPhone 8","iPhone10,2":"iPhone 8 Plus","iPhone10,5":"iPhone 8 Plus",
}
SPECS = {"iPhone4,1":("Apple A5","512 MB"),"iPhone5,1":("Apple A6","1 GB"),
         "iPhone5,2":("Apple A6","1 GB"),"iPhone5,3":("Apple A6","1 GB"),
         "iPhone5,4":("Apple A6","1 GB"),"iPhone6,1":("Apple A7","1 GB"),
         "iPhone6,2":("Apple A7","1 GB"),"iPhone7,2":("Apple A8","1 GB"),
         "iPhone8,1":("Apple A9","2 GB"),"iPhone8,2":("Apple A9","2 GB"),
         "iPhone8,4":("Apple A9","2 GB"),"iPhone9,1":("Apple A10 Fusion","2 GB")}

def run_cmd(args, timeout=12):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()
    except Exception as e:
        return 1, "", str(e)

def tool(name):
    return shutil.which(name) is not None

class Studio(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang = "en"
        self.dark = False
        self.udid = None
        self.info = {}
        self.firmwares = []
        self.downloaded = None
        self.setWindowTitle("iDevice Studio")
        self.setWindowIcon(QIcon(str(Path(__file__).parent / "assets" / "iDeviceStudio.ico")))
        self.resize(1320, 850)
        self.build_ui()
        self.apply_theme()
        self.refresh_devices()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_devices)
        self.timer.start(6000)

    def t(self, key): return TEXT[self.lang].get(key, key)

    def build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        outer = QHBoxLayout(central); outer.setContentsMargins(12,12,12,12); outer.setSpacing(12)
        self.sidebar = QFrame(); self.sidebar.setFixedWidth(225)
        side = QVBoxLayout(self.sidebar); side.setContentsMargins(14,18,14,18)
        brand = QLabel("◈  iDevice Studio"); brand.setObjectName("brand"); side.addWidget(brand)
        self.nav = QListWidget(); self.nav.setObjectName("nav")
        self.pages = QStackedWidget()
        self.page_names = ["home","device","firmware","mirror","actions","ipa","dfu","settings","about"]
        for k in self.page_names: self.nav.addItem(QListWidgetItem(self.t(k)))
        self.nav.currentRowChanged.connect(self.pages.setCurrentIndex)
        side.addWidget(self.nav,1)
        self.side_version = QLabel("iDevice Studio  •  v1.0.0"); side.addWidget(self.side_version)
        outer.addWidget(self.sidebar); outer.addWidget(self.pages,1)
        self.make_home(); self.make_device(); self.make_firmware(); self.make_mirror()
        self.make_actions(); self.make_ipa(); self.make_dfu(); self.make_settings(); self.make_about()
        self.nav.setCurrentRow(0)

    def header(self, title):
        w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(8,4,8,8)
        h=QLabel(title); h.setObjectName("pageTitle"); l.addWidget(h)
        return w,l

    def card(self, title, body=None):
        f=QFrame(); f.setObjectName("card"); v=QVBoxLayout(f); v.setContentsMargins(18,16,18,16)
        if title:
            lab=QLabel(title); lab.setObjectName("cardTitle"); v.addWidget(lab)
        if body: v.addWidget(body)
        return f,v

    def btn(self, text, fn, primary=False):
        b=QPushButton(text); b.setProperty("primary", primary); b.clicked.connect(fn); return b

    def make_home(self):
        w,l=self.header("Welcome to iDevice Studio")
        self.welcome=QLabel(self.t("welcome")); l.addWidget(self.welcome)
        top=QHBoxLayout()
        self.device_card, d=self.card("Connected device")
        self.device_status=QLabel(self.t("disconnected")); self.device_status.setObjectName("status")
        d.addWidget(self.device_status)
        self.device_summary=QLabel(self.t("empty")); self.device_summary.setWordWrap(True); d.addWidget(self.device_summary)
        self.device_picker=QComboBox(); self.device_picker.currentIndexChanged.connect(self.select_device); d.addWidget(self.device_picker)
        self.refresh_btn=self.btn(self.t("refresh"),self.refresh_devices); d.addWidget(self.refresh_btn)
        top.addWidget(self.device_card,2)
        actions, a=self.card("Quick actions")
        for key,fn in [("restart",self.restart_device),("shutdown",self.shutdown_device),("recovery",self.recovery_device),("dfu",lambda:self.nav.setCurrentRow(6))]:
            a.addWidget(self.btn(self.t(key),fn, key=="restart"))
        top.addWidget(actions,1)
        l.addLayout(top)
        bottom=QHBoxLayout()
        fw,fl=self.card("Firmware")
        self.fw_home=QLabel("Download signed firmware from ipsw.me for the connected device."); self.fw_home.setWordWrap(True); fl.addWidget(self.fw_home)
        fl.addWidget(self.btn(self.t("load_fw"),lambda:self.nav.setCurrentRow(2)))
        bottom.addWidget(fw)
        inf,iv=self.card("Device information")
        self.home_info=QLabel("—"); self.home_info.setWordWrap(True); iv.addWidget(self.home_info)
        bottom.addWidget(inf)
        guide,gv=self.card("DFU Guide")
        gv.addWidget(QLabel(self.t("guide")))
        gv.addWidget(self.btn("Open guide",lambda:self.nav.setCurrentRow(6)))
        bottom.addWidget(guide)
        l.addLayout(bottom); l.addStretch()
        self.pages.addWidget(w)

    def make_device(self):
        w,l=self.header("About Device")
        self.info_table=QTableWidget(0,2); self.info_table.horizontalHeader().setVisible(False)
        self.info_table.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeToContents)
        self.info_table.horizontalHeader().setSectionResizeMode(1,QHeaderView.Stretch)
        self.info_table.verticalHeader().setVisible(False)
        l.addWidget(self.info_table)
        l.addWidget(self.btn(self.t("refresh"),self.refresh_devices))
        self.pages.addWidget(w)

    def make_firmware(self):
        w,l=self.header("Firmware Center")
        l.addWidget(QLabel("Firmware catalogue is queried from the ipsw.me API. Signed status is displayed before download."))
        row=QHBoxLayout()
        self.fw_load_btn=self.btn(self.t("load_fw"),self.load_firmware,True); row.addWidget(self.fw_load_btn)
        self.fw_combo=QComboBox(); row.addWidget(self.fw_combo,1)
        l.addLayout(row)
        self.fw_table=QTableWidget(0,4); self.fw_table.setHorizontalHeaderLabels(["iOS version","Build","Signed","File size"])
        self.fw_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); l.addWidget(self.fw_table,1)
        l.addWidget(self.btn(self.t("download"),self.download_firmware))
        l.addWidget(self.btn(self.t("restore"),self.restore_firmware,True))
        self.pages.addWidget(w)

    def make_mirror(self):
        w,l=self.header("Screen Mirror")
        self.mirror_label=QLabel(self.t("mirror_old")); self.mirror_label.setWordWrap(True); l.addWidget(self.mirror_label)
        l.addWidget(self.btn(self.t("mirror_btn"),self.start_mirror,True))
        self.mirror_state=QLabel("Screen mirroring backend is not bundled in this initial build."); l.addWidget(self.mirror_state)
        l.addStretch(); self.pages.addWidget(w)

    def make_actions(self):
        w,l=self.header("Device Actions")
        for key,fn in [("restart",self.restart_device),("shutdown",self.shutdown_device),("recovery",self.recovery_device)]:
            l.addWidget(self.btn(self.t(key),fn, key=="restart"))
        l.addWidget(QLabel("DFU mode is entered manually with the device buttons. See the DFU Guide."))
        l.addStretch(); self.pages.addWidget(w)

    def make_ipa(self):
        w,l=self.header("Sideload IPA")
        l.addWidget(QLabel("Select an IPA package. Installation requires a trusted, paired device and compatible Apple device services."))
        l.addWidget(self.btn(self.t("select_ipa"),self.install_ipa,True))
        self.ipa_status=QLabel("No IPA selected."); l.addWidget(self.ipa_status)
        l.addStretch(); self.pages.addWidget(w)

    def make_dfu(self):
        w,l=self.header("DFU Guide")
        guide=QLabel(self.t("guide")); guide.setWordWrap(True); guide.setObjectName("guideText")
        l.addWidget(guide)
        l.addWidget(QLabel("Before starting, disconnect the device if needed, keep it connected to USB, and follow the exact button sequence for your model."))
        l.addStretch(); self.pages.addWidget(w)

    def make_settings(self):
        w,l=self.header("Settings")
        self.lang_combo=QComboBox()
        for code,name in [("en","English"),("uk","Українська"),("ru","Русский"),("es","Español")]:
            self.lang_combo.addItem(name,code)
        self.lang_combo.currentIndexChanged.connect(self.change_language)
        l.addWidget(QLabel("Language")); l.addWidget(self.lang_combo)
        self.theme_btn=self.btn("Switch Light / Dark",self.toggle_theme); l.addWidget(QLabel("Theme")); l.addWidget(self.theme_btn)
        l.addWidget(QLabel(self.t("requirements"))); l.addStretch()
        self.pages.addWidget(w)

    def make_about(self):
        w,l=self.header("About iDevice Studio")
        l.addWidget(QLabel("iDevice Studio v1.0.0\nAn independent community utility. Not affiliated with Apple Inc.\nFirmware catalogue: ipsw.me\nDevice communication: libimobiledevice tools."))
        l.addStretch(); self.pages.addWidget(w)

    def change_language(self):
        self.lang=self.lang_combo.currentData()
        for i,k in enumerate(self.page_names): self.nav.item(i).setText(self.t(k))
        self.welcome.setText(self.t("welcome")); self.refresh_btn.setText(self.t("refresh"))
        self.device_status.setText(self.t("connected") if self.udid else self.t("disconnected"))
        self.mirror_label.setText(self.t("mirror_old"))
        self.mirror_label.repaint()

    def toggle_theme(self):
        self.dark=not self.dark; self.apply_theme()

    def apply_theme(self):
        if self.dark:
            self.setStyleSheet("""
            QWidget{background:#101a2c;color:#eef4ff;font-size:14px}
            QFrame#card,QFrame#card QWidget{background:#17263d;border:1px solid #2d466b;border-radius:14px}
            QFrame#card QLabel{border:0;background:transparent}
            QFrame#brand{background:transparent}
            QListWidget{background:#0c1728;border:0;border-radius:14px;padding:8px}
            QListWidget::item{padding:13px;border-radius:9px} QListWidget::item:selected{background:#0879e8}
            QPushButton{background:#253a59;border:1px solid #405b83;border-radius:10px;padding:11px;text-align:left}
            QPushButton[primary="true"]{background:#0879e8;border-color:#168cff}
            QComboBox,QTableWidget{background:#17263d;border:1px solid #385274;border-radius:8px;padding:8px}
            QLabel#pageTitle{font-size:27px;font-weight:700} QLabel#cardTitle{font-size:17px;font-weight:700}
            QLabel#status{color:#49d98b;font-weight:700;font-size:16px}
            """)
        else:
            self.setStyleSheet("""
            QWidget{background:#f3f7ff;color:#15243c;font-size:14px}
            QFrame#card{background:white;border:1px solid #d8e4f6;border-radius:14px}
            QFrame#card QLabel{border:0;background:transparent}
            QListWidget{background:#10233e;color:white;border:0;border-radius:14px;padding:8px}
            QListWidget::item{padding:13px;border-radius:9px} QListWidget::item:selected{background:#0879e8}
            QPushButton{background:#edf3fc;border:1px solid #cfdbed;border-radius:10px;padding:11px;text-align:left}
            QPushButton[primary="true"]{background:#0879e8;color:white;border-color:#168cff}
            QComboBox,QTableWidget{background:white;border:1px solid #d2deef;border-radius:8px;padding:8px}
            QLabel#pageTitle{font-size:27px;font-weight:700;color:#10233e} QLabel#cardTitle{font-size:17px;font-weight:700}
            QLabel#status{color:#07934d;font-weight:700;font-size:16px}
            """)
        self.sidebar.setStyleSheet("background:transparent;border:0")
        self.nav.setStyleSheet(self.nav.styleSheet())

    def refresh_devices(self):
        self.device_picker.blockSignals(True); self.device_picker.clear()
        if tool("idevice_id"):
            code,out,err=run_cmd(["idevice_id","-l"])
            ids=[x.strip() for x in out.splitlines() if x.strip()]
        else: ids=[]
        for u in ids: self.device_picker.addItem(u,u)
        self.device_picker.blockSignals(False)
        if ids:
            self.device_picker.setCurrentIndex(0); self.udid=ids[0]; self.read_device()
        else:
            self.udid=None; self.info={}
            self.device_status.setText(self.t("disconnected"))
            self.device_summary.setText(self.t("empty"))
            self.home_info.setText("—"); self.populate_info()

    def select_device(self,index):
        if index>=0:
            self.udid=self.device_picker.itemData(index); self.read_device()

    def read_device(self):
        if not self.udid: return
        if not tool("ideviceinfo"):
            self.device_status.setText("Device found • ideviceinfo missing")
            self.device_summary.setText("Install the Apple device support tools to read details.")
            return
        code,out,err=run_cmd(["ideviceinfo","-u",self.udid],15)
        data={}
        for line in out.splitlines():
            if ": " in line:
                k,v=line.split(": ",1); data[k.strip()]=v.strip()
        self.info=data
        self.device_status.setText(self.t("connected"))
        product=data.get("ProductType","Unknown")
        model=MARKETING.get(product, product)
        ios=data.get("ProductVersion","Unknown")
        serial=data.get("SerialNumber","—")
        self.device_summary.setText(f"{model}  •  {product}\niOS {ios}\nSerial: {serial}")
        self.home_info.setText(f"{model} ({product})\n iOS {ios} • Build {data.get('BuildVersion','—')}\nSerial: {serial}")
        self.populate_info()

    def populate_info(self):
        d=self.info
        product=d.get("ProductType","—")
        model=MARKETING.get(product,product)
        chip,ram=SPECS.get(product,("Not available from standard device info","Not available"))
        rows=[
            ("Marketing name",model),("Technical model",product),("Serial number",d.get("SerialNumber","—")),
            ("IMEI",d.get("InternationalMobileEquipmentIdentity","—")),("MEID",d.get("MobileEquipmentIdentifier","—")),
            ("iOS version",d.get("ProductVersion","—")),("Build",d.get("BuildVersion","—")),
            ("Processor",chip),("RAM",ram),("Hardware",d.get("HardwareModel","—")),
            ("Device name",d.get("DeviceName","—")),("Wi-Fi address",d.get("WiFiAddress","—")),
            ("Bluetooth",d.get("BluetoothAddress","—")),("Battery / storage","Not exposed by every iOS version/tool build")
        ]
        self.info_table.setRowCount(len(rows))
        for r,(k,v) in enumerate(rows):
            self.info_table.setItem(r,0,QTableWidgetItem(k)); self.info_table.setItem(r,1,QTableWidgetItem(v))

    def require_device(self):
        if not self.udid:
            QMessageBox.information(self,APP_NAME,self.t("no_device")); return False
        return True

    def device_command(self, command):
        if not self.require_device(): return
        if not tool("idevicediagnostics"):
            QMessageBox.warning(self,APP_NAME,self.t("not_supported")); return
        code,out,err=run_cmd(["idevicediagnostics","-u",self.udid,command],20)
        QMessageBox.information(self,APP_NAME,out or err or ("Command finished." if code==0 else "Command failed."))

    def restart_device(self): self.device_command("restart")
    def shutdown_device(self): self.device_command("shutdown")

    def recovery_device(self):
        if not self.require_device(): return
        if not tool("ideviceenterrecovery"):
            QMessageBox.warning(self,APP_NAME,self.t("not_supported")); return
        code,out,err=run_cmd(["ideviceenterrecovery",self.udid],20)
        QMessageBox.information(self,APP_NAME,out or err or "Recovery command sent.")

    def load_firmware(self):
        if not self.require_device(): return
        product=self.info.get("ProductType","")
        if not product:
            QMessageBox.warning(self,APP_NAME,"Could not read ProductType. Unlock the device and tap Trust."); return
        try:
            url=API+urllib.parse.quote(product)
            with urllib.request.urlopen(url,timeout=20) as r: payload=json.loads(r.read().decode("utf-8"))
            self.firmwares=payload.get("firmwares",[])
            self.fw_combo.clear(); self.fw_table.setRowCount(len(self.firmwares))
            for i,fw in enumerate(self.firmwares):
                version=fw.get("version","?"); build=fw.get("buildid","?")
                signed=bool(fw.get("signed",False)); size=fw.get("filesize",0)
                self.fw_combo.addItem(f"iOS {version} • {build} • {'Signed' if signed else 'Unsigned'}",i)
                vals=[version,build,"Yes" if signed else "No",f"{size/1024**3:.2f} GB" if size else "—"]
                for c,val in enumerate(vals): self.fw_table.setItem(i,c,QTableWidgetItem(val))
        except Exception as e:
            QMessageBox.critical(self,APP_NAME,f"Firmware list could not be loaded:\n{e}")

    def download_firmware(self):
        idx=self.fw_combo.currentData()
        if idx is None or not self.firmwares:
            QMessageBox.information(self,APP_NAME,"Load and select a firmware first."); return
        fw=self.firmwares[idx]
        url=fw.get("url")
        if not url:
            QMessageBox.warning(self,APP_NAME,"The API did not return a download URL."); return
        filename=url.split("/")[-1].split("?")[0] or f"{fw.get('buildid','firmware')}.ipsw"
        path,_=QFileDialog.getSaveFileName(self,"Save IPSW",str(Path.home()/ "Downloads" / filename),"IPSW firmware (*.ipsw)")
        if not path: return
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"iDevice-Studio/1.0"})
            with urllib.request.urlopen(req,timeout=60) as response, open(path,"wb") as f:
                shutil.copyfileobj(response,f)
            self.downloaded=path
            QMessageBox.information(self,APP_NAME,f"Firmware downloaded:\n{path}")
        except Exception as e: QMessageBox.critical(self,APP_NAME,f"Download failed:\n{e}")

    def restore_firmware(self):
        if not self.require_device(): return
        if not self.downloaded or not Path(self.downloaded).exists():
            QMessageBox.information(self,APP_NAME,"Download an IPSW first."); return
        if not tool("idevicerestore"):
            QMessageBox.warning(self,APP_NAME,"idevicerestore is not installed. The firmware was downloaded, but restore cannot start."); return
        if QMessageBox.warning(self,APP_NAME,self.t("restore_warn"),QMessageBox.Yes|QMessageBox.No)!=QMessageBox.Yes: return
        QMessageBox.information(self,APP_NAME,"Restore backend invocation is intentionally not enabled in this starter build. Use a tested restore tool and verify device compatibility before proceeding.")

    def install_ipa(self):
        if not self.require_device(): return
        path,_=QFileDialog.getOpenFileName(self,self.t("select_ipa"),"","IPA packages (*.ipa)")
        if not path: return
        if not tool("ideviceinstaller"):
            QMessageBox.warning(self,APP_NAME,"ideviceinstaller is not installed. IPA installation is unavailable."); return
        if QMessageBox.question(self,APP_NAME,"Install this IPA on the connected device?")!=QMessageBox.Yes: return
        code,out,err=run_cmd(["ideviceinstaller","-u",self.udid,"-i",path],180)
        QMessageBox.information(self,APP_NAME,out or err or ("Installation complete." if code==0 else "Installation failed."))

    def start_mirror(self):
        version=self.info.get("ProductVersion","")
        try: major=int(version.split(".")[0])
        except: major=0
        if major>=16:
            QMessageBox.information(self,APP_NAME,"This device runs iOS 16 or newer. Screen mirroring is unavailable in this app build.")
        else:
            QMessageBox.information(self,APP_NAME,"The legacy iOS 6–15 mirroring backend is not included yet. This button is reserved for that integration.")

if __name__=="__main__":
    app=QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    window=Studio(); window.show()
    sys.exit(app.exec())
