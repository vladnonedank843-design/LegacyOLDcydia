LIGHT = dict(bg="#EAF3FC", card="#FFFFFF", text="#14263B", muted="#6B7F95", border="#D3E1F0",
             accent="#1E88E5", acc1="#3DB8FF", acc2="#1469D6", side1="#2EA8F2", side2="#0D4FB8")
DARK = dict(bg="#0E1621", card="#172230", text="#E6EFFA", muted="#8CA0B6", border="#25354A",
            accent="#3AA0F0", acc1="#35A9F5", acc2="#1B64D0", side1="#14344F", side2="#0A1B30")

QSS = """
* { font-family: "Segoe UI Variable", "Segoe UI", Arial, sans-serif; font-size: 13px; color: @text; }
QMainWindow, #root, #page { background: @bg; }
QScrollArea { border: none; background: transparent; }
QScrollArea > QWidget > QWidget { background: transparent; }
#side { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 @side1, stop:1 @side2); }
#side QLabel { color: white; background: transparent; }
#side QLabel#sub { color: rgba(255,255,255,0.75); font-size: 11px; }
#side QLabel#brand { font-size: 18px; font-weight: 700; }
QPushButton#nav { text-align: left; padding: 11px 16px; border: none; border-radius: 12px;
    color: rgba(255,255,255,0.88); background: transparent; font-size: 14px; }
QPushButton#nav:hover { background: rgba(255,255,255,0.14); }
QPushButton#nav:checked { background: rgba(255,255,255,0.26); color: white; font-weight: 600; }
#card { background: @card; border: 1px solid @border; border-radius: 16px; }
#card QLabel { background: transparent; }
QLabel#h1 { font-size: 24px; font-weight: 700; }
QLabel#h2 { font-size: 18px; font-weight: 700; }
QLabel#muted { color: @muted; }
QLabel#key { color: @muted; font-size: 11px; }
QLabel#val { font-size: 15px; font-weight: 600; }
QLabel#warn { color: #D9822B; font-weight: 600; }
QLabel#screen { background: #05090F; border-radius: 14px; color: #8CA0B6; }
QPushButton { background: @card; border: 1px solid @border; border-radius: 10px; padding: 9px 16px; }
QPushButton:hover { border-color: @accent; }
QPushButton:disabled { color: @muted; }
QPushButton#primary { border: none; color: white; font-weight: 600;
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 @acc1, stop:1 @acc2); }
QPushButton#primary:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #62C8FF, stop:1 @acc2); }
QPushButton#primary:disabled { background: @border; color: @muted; }
QPushButton#danger { color: #E5484D; }
QComboBox, QLineEdit { background: @card; border: 1px solid @border; border-radius: 10px; padding: 8px 12px; }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView { background: @card; border: 1px solid @border;
    selection-background-color: @accent; selection-color: white; }
QProgressBar { background: @border; border: none; border-radius: 5px; max-height: 10px; min-height: 10px; color: transparent; }
QProgressBar::chunk { border-radius: 5px;
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 @acc1, stop:1 @acc2); }
QTableWidget { background: @card; border: 1px solid @border; border-radius: 12px; gridline-color: transparent;
    selection-background-color: @accent; selection-color: white; }
QTableWidget::item { padding: 6px; }
QHeaderView::section { background: @bg; border: none; padding: 8px; color: @muted; }
QPlainTextEdit { background: @card; border: 1px solid @border; border-radius: 10px; font-family: Consolas, monospace; }
QCheckBox { spacing: 8px; }
QScrollBar:vertical { background: transparent; width: 10px; }
QScrollBar::handle:vertical { background: @border; border-radius: 5px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QMessageBox { background: @card; }
"""


def qss(dark):
    c = DARK if dark else LIGHT
    s = QSS
    for k in sorted(c, key=len, reverse=True):
        s = s.replace("@" + k, c[k])
    return s
