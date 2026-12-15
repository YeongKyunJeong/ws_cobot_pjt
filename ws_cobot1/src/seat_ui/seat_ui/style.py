"""전체 Qt 스타일시트 (어두운 HMI 테마)."""

from .constants import BG, BLUE, BLUE_DIM, LINE, MUTED, PANEL, PANEL2, TEXT


STYLE = f"""
QWidget {{ background:{BG}; color:{TEXT}; font-size:14px; }}
QLabel {{ background:transparent; }}
QSlider {{ background:transparent; }}
QFrame#panel {{ background:{PANEL}; border:1px solid {LINE}; border-radius:10px; }}
QFrame#topbar {{ background:{PANEL}; border:none; border-bottom:1px solid {LINE}; }}
QFrame#drawer {{ background:#181D23; border:none; border-top:1px solid {LINE}; }}
QFrame#bottombar {{ background:{PANEL}; border:none; border-top:1px solid {LINE}; }}
QFrame#banner {{ background:#2A2416; border:1px solid #5A4A22; border-radius:7px; }}
QFrame#help {{ background:#2A323C; border:1px solid #4A5563; border-radius:10px; }}
QFrame#help QLabel {{ font-size:13px; }}
QScrollArea {{ border:none; }}
QPushButton {{ background:{PANEL2}; border:1px solid {LINE}; border-radius:8px;
              padding:6px 16px; color:{TEXT}; }}
QPushButton:hover {{ border-color:#56626F; }}
QPushButton:pressed {{ background:#1A2027; }}
QPushButton:disabled {{ color:#5A6472; background:#191E24; border-color:#272E36; }}
QPushButton#seg {{ padding:5px 14px; }}
QPushButton#seg:checked {{ background:{BLUE}; border-color:{BLUE}; color:white;
    font-weight:bold; }}
QPushButton#chip {{ padding:2px 10px; font-size:12px; border-radius:10px; }}
QPushButton#chip:checked {{ background:#2B3643; border-color:#56626F; color:white;
    font-weight:bold; }}
QPushButton#small {{ padding:3px 12px; font-size:12px; border-radius:6px; }}
QPushButton#primary {{ background:{BLUE}; border:none; color:white; font-size:16px;
    font-weight:bold; }}
QPushButton#start {{ background:#15803D; border:none; color:white; font-size:19px;
    font-weight:bold; }}
QPushButton#pause {{ background:#B45309; border:none; color:white; font-size:19px;
    font-weight:bold; }}
QPushButton#reset {{ background:#3A4655; border:none; color:white; font-size:19px;
    font-weight:bold; }}
QPushButton#start:hover, QPushButton#pause:hover,
QPushButton#reset:hover {{ border:2px solid #E8ECF1; }}
QPushButton#start:disabled, QPushButton#pause:disabled, QPushButton#reset:disabled {{
    background:#191E24; color:#4E5866; border:1px solid #272E36; }}
QPushButton#estop {{ background:#DC2626; border:3px solid #7F1D1D; color:white;
                    font-size:22px; font-weight:bold; }}
QPushButton#estop:pressed {{ background:#991B1B; }}
QLineEdit {{ background:{PANEL2}; border:1px solid {LINE}; border-radius:8px; padding:10px 12px;
            font-size:16px; }}
QLineEdit:focus {{ border-color:{BLUE}; }}
QPlainTextEdit {{ background:#11151A; border:1px solid {LINE}; border-radius:8px;
                 font-family:monospace; font-size:12px; padding:4px; }}
QTableWidget {{ background:{PANEL}; alternate-background-color:{PANEL2}; gridline-color:{LINE};
               border:1px solid {LINE}; border-radius:6px; font-size:13px; }}
QTableWidget::item:selected {{ background:{BLUE_DIM}; color:white; }}
QHeaderView::section {{ background:{PANEL2}; color:{MUTED}; border:none;
                       border-bottom:1px solid {LINE}; padding:5px; font-size:12px; }}
QSlider::groove:horizontal {{ height:8px; background:{PANEL2}; border:1px solid {LINE};
    border-radius:4px; }}
QSlider::sub-page:horizontal {{ background:{BLUE}; border-radius:4px; }}
QSlider::handle:horizontal {{ background:#E8ECF1; border:2px solid {BLUE}; width:22px; height:22px;
                             margin:-9px 0; border-radius:12px; }}
QSlider::sub-page:horizontal:disabled {{ background:#2B4566; }}
QSlider::handle:horizontal:disabled {{ background:#4E5866; border-color:#3A4655; }}
QMessageBox QLabel {{ font-size:15px; }}
QToolTip {{ background:#2A323C; color:{TEXT}; border:1px solid #4A5563; padding:4px; }}
"""
