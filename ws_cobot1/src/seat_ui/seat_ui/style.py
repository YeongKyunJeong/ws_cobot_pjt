"""전체 Qt 스타일시트 (진한 파랑 · 흰색 테마)."""

from .constants import (
    BAR, BAR_CHIP, BAR_CHIP_TEXT, BAR_LINE, BAR_TEXT, BG, BLUE, BLUE_DIM, BLUE_TEXT, LINE, MUTED,
    PANEL, PANEL2, TEXT,
)


STYLE = f"""
QWidget {{ background:{BG}; color:{TEXT}; font-size:16px; }}
QLabel {{ background:transparent; }}
QFrame#panel {{ background:{PANEL}; border:1px solid {LINE}; border-radius:10px; }}
QFrame#topbar {{ background:{BAR}; border:none; border-bottom:1px solid {BAR_LINE}; }}
QFrame#drawer {{ background:#E3EEFD; border:none; border-top:1px solid {LINE}; }}
QFrame#bottombar {{ background:{BAR}; border:none; border-top:1px solid {BAR_LINE}; }}
QFrame#banner {{ background:{BLUE_DIM}; border:1px solid #3B82F6; border-radius:7px; }}
QFrame#help {{ background:{PANEL}; border:1px solid #3B82F6; border-radius:10px; }}
QFrame#help QLabel {{ font-size:15px; }}
QFrame#topbar QLabel {{ color:{BAR_TEXT}; }}
QFrame#topbar QPushButton {{ background:{BAR_CHIP}; border:1px solid #4C7BE0; color:{BAR_TEXT}; }}
QFrame#topbar QPushButton:hover {{ border-color:{BAR_TEXT}; }}
QFrame#topbar QPushButton:disabled {{ background:{BAR}; color:{BAR_CHIP_TEXT};
    border-color:#3B63C9; }}
QScrollArea {{ border:none; }}
QPushButton {{ background:{PANEL2}; border:1px solid {LINE}; border-radius:8px;
              padding:6px 16px; color:{TEXT}; }}
QPushButton:hover {{ border-color:{BLUE}; }}
QPushButton:pressed {{ background:#CFE0F7; }}
QPushButton:disabled {{ color:#7F97BD; background:#E6EDF6; border-color:#D3DFEE; }}
QPushButton#seg {{ padding:6px 18px; }}
QPushButton#seg:checked {{ background:{BLUE}; border-color:{BLUE}; color:white;
    font-weight:bold; }}
QPushButton#chip {{ padding:3px 12px; font-size:14px; border-radius:10px; }}
QPushButton#chip:checked {{ background:{BLUE_DIM}; border-color:{BLUE}; color:{BLUE_TEXT};
    font-weight:bold; }}
QPushButton#small {{ padding:4px 14px; font-size:14px; border-radius:6px; }}
QPushButton#arm {{ padding:6px 16px; background:{PANEL}; border:2px solid #B45309;
    color:#92400E; font-weight:bold; }}
QPushButton#arm:checked {{ background:#B45309; color:white; }}
QPushButton#arm:disabled {{ color:#7F97BD; background:#E6EDF6; border:1px solid #D3DFEE; }}
QPushButton#mstop {{ padding:6px 18px; background:#DC2626; border:2px solid #7F1D1D; color:white;
    font-weight:bold; }}
QPushButton#mhome {{ padding:6px 16px; background:{PANEL}; border:2px solid {BLUE};
    color:{BLUE_TEXT}; font-weight:bold; }}
QPushButton#mhome:disabled {{ color:#7F97BD; background:#E6EDF6; border:1px solid #D3DFEE; }}
QPushButton#mstop:disabled {{ color:#7F97BD; background:#E6EDF6; border:1px solid #D3DFEE; }}
QSlider::groove:horizontal {{ height:8px; background:{PANEL2}; border-radius:4px; }}
QSlider::handle:horizontal {{ background:{BLUE}; width:24px; margin:-9px 0; border-radius:12px; }}
QSlider::handle:horizontal:disabled {{ background:#9FB6DA; }}
QPushButton#primary {{ background:{BLUE}; border:none; color:white; font-size:18px;
    font-weight:bold; }}
QPushButton#start {{ background:#15803D; border:none; color:white; font-size:22px;
    font-weight:bold; }}
QPushButton#pause {{ background:#B45309; border:none; color:white; font-size:22px;
    font-weight:bold; }}
QPushButton#reset {{ background:#64748B; border:none; color:white; font-size:22px;
    font-weight:bold; }}
QPushButton#start:hover, QPushButton#pause:hover,
QPushButton#reset:hover {{ border:2px solid {TEXT}; }}
QPushButton#start:disabled, QPushButton#pause:disabled, QPushButton#reset:disabled {{
    background:#E6EDF6; color:#7F97BD; border:1px solid #D3DFEE; }}
QPushButton#estop {{ background:#DC2626; border:3px solid #7F1D1D; color:white;
                    font-size:24px; font-weight:bold; }}
QPushButton#estop:pressed {{ background:#991B1B; }}
QLineEdit {{ background:{PANEL2}; border:1px solid {LINE}; border-radius:8px; padding:10px 12px;
            font-size:18px; }}
QLineEdit:focus {{ border-color:{BLUE}; }}
QComboBox {{ background:{PANEL2}; border:1px solid {LINE}; border-radius:8px;
            padding:6px 36px 6px 14px; font-size:17px; font-weight:bold; color:{TEXT}; }}
QComboBox:hover, QComboBox:focus {{ border-color:{BLUE}; }}
QComboBox:disabled {{ color:#7F97BD; background:#E6EDF6; border-color:#D3DFEE; }}
QComboBox::drop-down {{ subcontrol-origin:padding; subcontrol-position:center right;
    width:30px; border:none; border-left:1px solid {LINE}; }}
QComboBox::down-arrow {{ image:none; width:0; height:0; }}
QComboBox QAbstractItemView {{ background:{PANEL}; border:1px solid {BLUE}; border-radius:6px;
    selection-background-color:{BLUE}; selection-color:white; font-size:17px; padding:4px;
    outline:0; }}
QLineEdit#num {{ padding:4px 8px; font-size:16px; border-radius:6px; }}
QLineEdit#num:disabled {{ color:#7F97BD; background:#E6EDF6; border-color:#D3DFEE; }}
QPlainTextEdit {{ background:#F8FBFF; border:1px solid {LINE}; border-radius:8px;
                 font-family:monospace; font-size:14px; padding:4px; }}
QTableWidget {{ background:{PANEL}; alternate-background-color:#F1F6FE; gridline-color:{LINE};
               border:1px solid {LINE}; border-radius:6px; font-size:15px; }}
QTableWidget::item:selected {{ background:{BLUE}; color:white; }}
QHeaderView::section {{ background:{PANEL2}; color:{MUTED}; border:none;
                       border-bottom:1px solid {LINE}; padding:5px; font-size:14px; }}
QProgressBar {{ background:{BAR_CHIP}; border:1px solid #4C7BE0; border-radius:6px; }}
QProgressBar::chunk {{ background:#93C5FD; border-radius:5px; }}
QProgressBar::chunk:disabled {{ background:#6F93D8; }}
QScrollBar:vertical {{ background:transparent; width:10px; margin:2px; }}
QScrollBar:horizontal {{ background:transparent; height:10px; margin:2px; }}
QScrollBar::handle:vertical {{ background:{PANEL2}; border-radius:4px; min-height:30px; }}
QScrollBar::handle:horizontal {{ background:{PANEL2}; border-radius:4px; min-width:30px; }}
QScrollBar::handle:hover {{ background:#7FA6E3; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width:0px; height:0px; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background:transparent; }}
QMessageBox QLabel {{ font-size:17px; }}
QToolTip {{ background:{PANEL}; color:{TEXT}; border:1px solid #3B82F6; padding:4px; }}
"""
