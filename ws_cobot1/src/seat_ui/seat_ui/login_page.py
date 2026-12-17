"""로그인 화면 (데모 계정 admin / 0000)."""

from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtWidgets import QLineEdit, QPushButton, QVBoxLayout, QWidget

from .constants import MUTED, RED, TEXT
from .widgets import label, panel


class LoginPage(QWidget):

    logged_in = pyqtSignal()

    def __init__(self):
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setAlignment(Qt.AlignCenter)
        card = panel()
        card.setFixedWidth(500)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(44, 44, 44, 36)
        lay.setSpacing(14)
        lay.addWidget(label('Seat Cushion HMI', 28, TEXT, True), 0, Qt.AlignCenter)
        lay.addWidget(label('HMI 로그인', 16, MUTED), 0, Qt.AlignCenter)
        lay.addSpacing(8)
        self.uid = QLineEdit()
        self.uid.setPlaceholderText('아이디')
        self.pw = QLineEdit()
        self.pw.setPlaceholderText('비밀번호')
        self.pw.setEchoMode(QLineEdit.Password)
        self.button = QPushButton('로그인')
        self.button.setObjectName('primary')
        self.button.setMinimumHeight(52)
        self.error = label('', 15, RED)
        self.error.setMinimumHeight(22)
        for w in (self.uid, self.pw, self.button, self.error):
            lay.addWidget(w)
        outer.addWidget(card)
        self.button.clicked.connect(self.try_login)
        self.uid.returnPressed.connect(self.try_login)
        self.pw.returnPressed.connect(self.try_login)
        self.uid.textEdited.connect(lambda _t: self.error.setText(''))
        self.pw.textEdited.connect(lambda _t: self.error.setText(''))

    def try_login(self):
        if self.uid.text() == 'admin' and self.pw.text() == '0000':   # 데모 계정
            self.error.setText('')
            self.logged_in.emit()
        else:
            self.error.setText('아이디 또는 비밀번호가 올바르지 않습니다')
            self.pw.clear()
            self.pw.setFocus()

    def reset(self):
        self.uid.clear()
        self.pw.clear()
        self.error.setText('')
        self.uid.setFocus()
