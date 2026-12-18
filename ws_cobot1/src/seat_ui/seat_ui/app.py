"""
창과 실행 진입점.

- ``ros2 run seat_ui ui_bridge``: 실제 셀 (rclpy 노드 ui_bridge).
- ``ros2 run seat_ui ui_bridge_demo`` 또는 ``python3 -m seat_ui``: 로봇 없는 데모.
  데모 단축키 Ctrl+E = 테스트 오류, Ctrl+D = 통신 끊김 / 복구.

둘 다 작업자용 웹 화면(seat_ui/web)을 같이 띄웁니다: http://<이 PC IP>:8080
(실제 셀은 ``-p web_port:=8080``, 데모는 환경변수 SEAT_WEB_PORT. 0이면 끔)
"""

import os
import signal
import sys

from PyQt5.QtCore import QEvent, Qt, QTimer
from PyQt5.QtGui import QFont, QKeySequence
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox, QShortcut, QStackedWidget

from .constants import ESTOP, INFO, PAUSED, READY
from .history_db import HistoryDB
from .login_page import LoginPage
from .main_page import MainPage
from .style import STYLE
from .web.state import WebState

WINDOW_SIZE = (1920, 1080)      # 기본 창 크기: FHD 16:9. 화면은 이 크기에 맞춰 다듬었습니다


class MainWindow(QMainWindow):

    def __init__(self, backend, title='Seat Cushion HMI', web_state=None):
        super().__init__()
        self.web_state = web_state if web_state is not None else WebState()
        self.setWindowTitle(title)
        self.resize(*WINDOW_SIZE)
        self.backend = backend
        self.db = HistoryDB()
        self.pages = QStackedWidget()
        self.login = LoginPage()
        self.main = MainPage(self.backend, self.db, self.web_state)
        self.pages.addWidget(self.login)
        self.pages.addWidget(self.main)
        self.setCentralWidget(self.pages)
        self.login.logged_in.connect(self._to_main)
        self.main.logout.connect(self._to_login)
        if hasattr(backend, 'inject_error'):        # 데모 백엔드만
            QShortcut(QKeySequence('Ctrl+E'), self, activated=backend.inject_error)
            QShortcut(QKeySequence('Ctrl+D'), self, activated=backend.toggle_link)

    def changeEvent(self, e):
        # 최대화를 풀면 창 관리자(GNOME)가 창을 75 % 크기로 줄입니다. 처음 크기로 되돌립니다
        super().changeEvent(e)
        if e.type() != QEvent.WindowStateChange:
            return
        big = Qt.WindowMaximized | Qt.WindowFullScreen
        if e.oldState() & big and not self.windowState() & (big | Qt.WindowMinimized):
            QTimer.singleShot(0, lambda: place_window(self))

    def _to_main(self):
        self.main.on_login(self.login.uid.text())
        self.pages.setCurrentWidget(self.main)
        self.web_state.set_login(True)          # 웹 화면: 메인 화면을 보여 줌

    def _to_login(self):
        self.login.reset()
        self.pages.setCurrentWidget(self.login)
        self.web_state.set_login(False)         # 웹 화면: "HMI 로그인이 필요합니다"

    def closeEvent(self, e):
        m = self.main
        st = m.cell['state']
        # 대기 · 일시정지 · 비상정지에서 닫을 수 있음 (로봇이 멈춰 있음).
        # 일시정지 · 비상정지라도 리셋으로 홈에 가는 중이면 로봇이 움직이므로 막음
        closable = (not m.link_ok or st == READY
                    or (st in (PAUSED, ESTOP) and not m.resetting))
        if not closable:
            m.log(INFO, '접속', '작동 중 창 닫기를 막았습니다')
            QMessageBox.warning(self, '종료할 수 없음', '로봇 작동 중에는 창을 닫을 수 없습니다.\n'
                                '대기 · 일시정지 · 비상정지 상태에서 닫으세요.')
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


def place_window(window):
    """창을 기본 크기(WINDOW_SIZE, FHD 1920 × 1080)로 화면 가운데에 둡니다."""
    # 화면의 쓸 수 있는 영역이 더 작으면 창 관리자가 그 영역에 맞춥니다
    window.resize(*WINDOW_SIZE)
    area = window.screen().availableGeometry()
    window.move(area.left() + max(0, (area.width() - WINDOW_SIZE[0]) // 2),
                area.top() + max(0, (area.height() - WINDOW_SIZE[1]) // 2))


def show_window(window):
    """창을 기본 크기로 화면 가운데에 띄웁니다."""
    place_window(window)
    window.show()


def start_web(state, port, log=print):
    """작업자용 웹 서버를 띄웁니다. port 0이면 끔. 실패해도(포트 사용 중 등) HMI는 그대로 뜹니다."""
    if not port:
        return None
    try:
        from .web.server import WebServer
        server = WebServer(state, port=port)
        log(f'작업자용 웹 화면: http://<이 PC IP>:{server.start()}')
        return server
    except (ImportError, OSError) as exc:      # Flask 없음 · 포트 사용 중
        log(f'작업자용 웹 화면을 띄우지 못했습니다: {exc}')
        return None


def demo_main():
    """로봇 없이 데모 백엔드로 실행합니다."""
    from .sim_backend import SimBackend
    app = make_app(sys.argv)
    window = MainWindow(SimBackend(), 'Seat Cushion HMI (Demo)')
    web = start_web(window.web_state, int(os.environ.get('SEAT_WEB_PORT', '8080')))
    show_window(window)
    code = app.exec_()
    if web:
        web.stop()
    sys.exit(code)
