"""
창과 실행 진입점.

- ``ros2 run seat_ui ui_bridge``: 실제 셀 (rclpy 노드 ui_bridge).
- ``ros2 run seat_ui ui_bridge_demo`` 또는 ``python3 -m seat_ui``: 로봇 없는 데모.
  데모 단축키 Ctrl+E = 테스트 오류, Ctrl+D = 통신 끊김 / 복구.
"""

import signal
import sys

from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QFont, QKeySequence
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox, QShortcut, QStackedWidget

from .constants import INFO, PAUSED, READY
from .history_db import HistoryDB
from .login_page import LoginPage
from .main_page import MainPage
from .style import STYLE


class MainWindow(QMainWindow):

    def __init__(self, backend, title='시트 쿠션 검사 HMI'):
        super().__init__()
        self.setWindowTitle(title)
        self.resize(1600, 960)          # 최대화를 풀었을 때의 크기
        self.backend = backend
        self.db = HistoryDB()
        self.pages = QStackedWidget()
        self.login = LoginPage()
        self.main = MainPage(self.backend, self.db)
        self.pages.addWidget(self.login)
        self.pages.addWidget(self.main)
        self.setCentralWidget(self.pages)
        self.login.logged_in.connect(self._to_main)
        self.main.logout.connect(self._to_login)
        if hasattr(backend, 'inject_error'):        # 데모 백엔드만
            QShortcut(QKeySequence('Ctrl+E'), self, activated=backend.inject_error)
            QShortcut(QKeySequence('Ctrl+D'), self, activated=backend.toggle_link)

    def _to_main(self):
        self.main.on_login(self.login.uid.text())
        self.pages.setCurrentWidget(self.main)

    def _to_login(self):
        self.login.reset()
        self.pages.setCurrentWidget(self.login)

    def closeEvent(self, e):
        m = self.main
        st = m.cell['state']
        # 대기 · 일시정지에서 닫을 수 있음. 일시정지라도 리셋으로 홈에 가는 중이면 로봇이 움직이므로 막음
        closable = (not m.link_ok or st == READY
                    or (st == PAUSED and not m.resetting))
        if not closable:
            m.log(INFO, '접속', '작동 중 창 닫기를 막았습니다')
            QMessageBox.warning(self, '종료할 수 없음', '로봇 작동 중에는 창을 닫을 수 없습니다.\n'
                                '대기 또는 일시정지 상태에서 닫으세요.')
            e.ignore()
        else:
            self.db.close()
            e.accept()


def make_app(argv):
    """QApplication을 만들고 Ctrl+C로 끝낼 수 있게 합니다."""
    app = QApplication(argv)
    app.setFont(QFont('Noto Sans CJK KR', 10))
    app.setStyleSheet(STYLE)
    signal.signal(signal.SIGINT, lambda *_: app.quit())
    timer = QTimer(app)                 # 파이썬이 Ctrl+C를 받을 틈을 줍니다
    timer.timeout.connect(lambda: None)
    timer.start(200)
    return app


def demo_main():
    """로봇 없이 데모 백엔드로 실행합니다."""
    from .sim_backend import SimBackend
    app = make_app(sys.argv)
    window = MainWindow(SimBackend(), '시트 쿠션 검사 HMI (데모)')
    window.showMaximized()          # 항상 화면 가득 (창 최대화)
    sys.exit(app.exec_())
