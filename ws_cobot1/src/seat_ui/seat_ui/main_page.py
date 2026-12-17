"""검사 화면: 상단 바, 시트별 보기, 점 상세 · 알람 이력, 로그 서랍, 팝업 창, 하단 버튼."""

from functools import partial
import math
import re
import time

from PyQt5.QtCore import pyqtSignal, QElapsedTimer, Qt, QTimer
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QAbstractItemView, QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel,
    QMessageBox, QPlainTextEdit, QPushButton, QScrollArea, QSizePolicy,
    QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from .constants import (
    AMBER, BAR_ERR, BAR_MUTED, BAR_TEXT, BLUE, BLUE_DIM, BLUE_TEXT, CHECK9, DEFECT_TEXT,
    ERR, ERROR, ESTOP, FAIL, GRADE_COLOR, GRADE_TEXT, GREEN, grip_width_mm, INFO,
    JOINT_STALE_S, JOINTS, LAMP_COLOR, LEVEL_NAME, LINE, LINK_TIMEOUT, LOG_LINES, MANUAL, MUTED,
    P_DONE, P_FAIL, P_MISS, P_NOW, P_NOW_LINE, P_OK, P_REWORK, P_TODO, PANEL, PANEL2, PASS,
    PAUSED, POINTS,
    POINTS_ROBOT, PRESS27, READY, RED, RED_SOFT, REWORK, RUNNING, STATE_COLOR_BAR,
    STATE_TEXT, STEP_NAMES, STIFFNESS, TARGET_CHECKED, TARGET_DEFECT, TARGET_LINE_AVG,
    TARGET_NORMAL, TEXT, THICKNESS, TORQUE_REF, VIOLET, WARN,
)
from .convert import (
    estimate_stiffness, force_text, joint_order, joint_torques, speed_text,
)
from .drawing import flagged_points, render_heatmap, thick_text
from .guide import guide
from .judge_help import (
    extra_reasons, method_html, point_reasons, reason_html, sheet_html,
)
from .plots import add_sample, CurvePlot, StiffPlot
try:                                    # matplotlib 3D 히트맵 (없으면 QPainter로 그린 3D)
    from .heat3d import Heat3DView
except ImportError:
    Heat3DView = None
from .widgets import (
    dot_icon, GradeTile, label, Lamp, panel, ResultView, SheetCanvas, StageBar, StepBar,
)


def new_record(item):
    """시트 한 장의 화면 기록."""
    return {'item': item, 'slot': 0, 'measured': {}, 'extras': [], 'result': None,
            'final': False,
            'done': False, 'grade': None, 'finished': None,
            'step_times': {}, 'robot_times': {},   # 단계 → 초 (HMI 측정 / InspectionResult.step_times)
            'check9': {},       # PRESS27 점 번호(1~27) → '의심' · '이상' · '작은 기공' · '정상' · '애매'
            # 그래프 (/inspection/live): 점 키(27점 = 번호 0부터, CHECK9 = 이름표) → 곡선
            'curves': {}}


HELP_TEXT = [
    ('작업 시작', '대기 상태에서 다음 칸의 시트부터 검사를 시작해요. 새 작업을 시작하면 화면의 '
              '시트 이력, 로그, 알람 이력이 비워져요 (기록은 DB에 남아요).'),
    ('일시정지 / 재개', '동작을 멈추고 손을 위로 빼요. 재개하면 멈춘 단계부터 이어서 해요. '
                  '측정 중(4~6단계)에 멈췄으면 홈을 거쳐 1번 점부터 다시 재고, 화면의 이전 측정값은 '
                  '버려요.'),
    ('리셋', '일시정지 · 오류 · 비상정지에서만 눌러요. 누르기 전에 시트를 투입대 그 칸(또는 등급 칸)에, '
           '펜은 펜꽂이에 다시 놓아요. 알람을 지우고 홈으로 간 뒤 대기하고, 시작하면 그 시트를 '
           '1단계부터 다시 검사해요.'),
    ('비상정지', '로봇을 즉시 멈춰요. 언제든 누를 수 있어요. 위험할 때는 컨트롤러의 실물 '
             '비상정지 버튼을 누르세요.'),
]
LIVE_STALE_S = 1.5      # 이만큼 /inspection/live가 안 오면 실시간 칸을 지움
LIVE_TARGET_N = 25.0    # 실시간 힘 막대의 끝 (검사 target_force_n)
MOTION_STALE_S = 2.0    # 속도 · 외력이 이만큼 안 오면 '-'
SIDE_GROW_S = 1.0       # 점 상세 글자를 다시 키우기 전에 기다리는 시간
SCROLL_BG = f'QScrollArea, QScrollArea > QWidget > QWidget {{background:{PANEL};}}'
LEVEL_TEXT_COLOR = {INFO: '#1D4ED8', WARN: '#B45309', ERR: '#B91C1C'}
POINT_COLUMNS = ['번호', '좌표 (mm)', '위치', '힘 (N)', '깊이 (mm)', '두께 (mm)', '강성 (%)']


def check9_label(extras, zone, x, y):
    """지금 누르는 CHECK9 점의 이름표. 이미 잰 자리를 다시 누르면 그 이름표를 그대로 씁니다."""
    same = [e for e in extras if e['zone'] == zone]
    again = next((e for e in same
                  if abs(e['x_mm'] - x) < 1 and abs(e['y_mm'] - y) < 1), None)
    return again['label'] if again else f'{zone}-{len(same) + 1}'


class MainPage(QWidget):

    logout = pyqtSignal()

    def __init__(self, backend, db):
        super().__init__()
        self.backend, self.db = backend, db
        self.user = 'admin'
        self.cell = backend.snapshot()
        self.prev_counts = self._counts(self.cell)
        self.records = {}                     # item_id → 시트 기록 (이번 작업)
        self.live_item, self.view_item, self.follow = 0, 0, True
        self.run_open = False
        self.run_started = False          # 새 작업을 연 뒤 RUNNING을 한 번이라도 받았는지
        self.alarms, self.logs, self.log_level = [], [], None
        self.current_pos, self.current_msg = None, None
        self.live_msg = None                  # 지금 누르는 점의 실시간 값 (/inspection/live)
        self.live_buf = None                  # 지금 누르는 점의 곡선 (끝나면 rec['curves']로)
        self.view, self.kind = 0, STIFFNESS
        self.dim = 0                          # 히트맵 0 = 2D, 1 = 3D
        self.accum_ms = 0
        self.clock = QElapsedTimer()
        self.last_rx, self.latency, self.link_ok = time.monotonic(), None, True
        self.cur_step = None                  # (item, step, 작동 구간 시작 시각 또는 None) 지금 단계
        self.resetting = False                # 리셋을 받아 홈으로 가는 중 (READY가 될 때까지)
        db.on_error = lambda text: self.log(WARN, '기록', text)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._top_bar())
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self._body())
        root.addWidget(scroll, 1)
        root.addWidget(self._log_drawer())
        root.addWidget(self._bottom_bar())
        self._help_popup()
        self._points_popup()
        self._times_popup()
        self._robot_popup()
        self._judge_popup()
        self.popups = (self.help, self.points, self.times, self.robot_win, self.judge_win)
        self.heat_cache = None                # (키, 2D 히트맵 그림): 지금 보는 것 한 장만
        self.joint_msg, self.joint_rx, self.joint_moving = None, 0.0, False
        self.grip_msg, self.grip_rx = None, 0.0

        backend.state.connect(self.on_state)
        backend.point.connect(self.on_point)
        backend.live.connect(self.on_live)
        backend.judged.connect(self.on_judged)
        backend.result.connect(self.on_result)
        backend.joints.connect(self.on_joints)
        backend.gripper.connect(self.on_gripper)
        if hasattr(backend, 'motion'):
            backend.motion.connect(self.on_motion)
        backend.alarm.connect(self.on_alarm)
        backend.sheet_cleared.connect(self.on_sheet_cleared)
        self.tick = QTimer(self)
        self.tick.timeout.connect(self._on_tick)
        self.tick.start(250)
        self.on_state(self.cell)
        self._rebuild_chips()
        self._refresh_alarms()
        self._refresh_view()

    # ================================================================ 구성
    def _top_bar(self):
        bar = panel('topbar')
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(16, 10, 16, 10)
        lay.setSpacing(14)
        self.lamp = Lamp()
        self.state_text = label('', 17, BAR_TEXT, True)
        self.state_text.setMinimumWidth(70)
        self.stages = StageBar()
        self.count = label('', 17, BAR_TEXT)
        self.link = QLabel()
        self.link.setToolTip(f'/cell/state 수신 상태. {LINK_TIMEOUT:.0f}초 동안 안 오면 연결 끊김')
        self.elapsed = label('', 17, BAR_TEXT)
        self.elapsed.setToolTip('작업 경과 시간 (일시정지 중에는 멈춤)')
        self.logout_btn = QPushButton('로그아웃')
        self.logout_btn.setMinimumHeight(40)
        self.logout_btn.clicked.connect(self._logout)
        for w in (self.lamp, self.state_text):
            lay.addWidget(w)
        lay.addWidget(self.stages, 1)
        for w in (self.count, self.link, self.elapsed, self.logout_btn):
            lay.addWidget(w)
        return bar

    def _segmented(self, names, slot, checked=0):
        group = QButtonGroup(self)
        buttons = []
        for i, name in enumerate(names):
            b = QPushButton(name)
            b.setObjectName('seg')
            b.setCheckable(True)
            b.setChecked(i == checked)
            group.addButton(b, i)
            buttons.append(b)
        group.buttonClicked[int].connect(slot)
        return group, buttons

    def _body(self):
        body = QWidget()
        lay = QVBoxLayout(body)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(10)

        strip = panel()
        s = QHBoxLayout(strip)
        s.setContentsMargins(14, 8, 14, 8)
        self.item_text = label('', 16, MUTED)
        self.detail_text = label('', 17, TEXT, True)
        self.detail_text.setWordWrap(True)
        s.addWidget(self.item_text)
        s.addWidget(self.detail_text, 1)
        lay.addWidget(strip)

        row = QHBoxLayout()
        row.setSpacing(12)
        sheet_panel = panel()
        sp = QVBoxLayout(sheet_panel)
        sp.setContentsMargins(14, 10, 14, 12)
        sp.setSpacing(8)

        chips_row = QHBoxLayout()
        chips_row.setSpacing(8)
        chips_row.addWidget(label('시트', 16, MUTED))
        self.chip_area = QScrollArea()
        self.chip_area.setWidgetResizable(True)
        self.chip_area.setFixedHeight(44)
        self.chip_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.chip_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.chip_area.setStyleSheet(SCROLL_BG)
        holder = QWidget()
        self.chip_lay = QHBoxLayout(holder)
        self.chip_lay.setContentsMargins(0, 0, 0, 0)
        self.chip_lay.setSpacing(6)
        self.chip_area.setWidget(holder)
        chips_row.addWidget(self.chip_area, 1)
        sp.addLayout(chips_row)

        self.banner = QFrame()
        self.banner.setObjectName('banner')
        bl = QHBoxLayout(self.banner)
        bl.setContentsMargins(12, 5, 8, 5)
        self.banner_text = label('', 15, TEXT, True)
        back = QPushButton('현재 작업으로')
        back.setObjectName('small')
        back.clicked.connect(lambda: self._view_sheet(self.live_item))
        bl.addWidget(self.banner_text, 1)
        bl.addWidget(back)
        sp.addWidget(self.banner)

        head = QHBoxLayout()
        self.view_group, view_buttons = self._segmented(['누름 시트', '히트맵', '판정 결과'], self._set_view)
        for b in view_buttons:
            head.addWidget(b)
        head.addSpacing(14)
        self.dim_group, self.dim_buttons = self._segmented(['2D', '3D'], self._set_dim)
        for b in self.dim_buttons:              # 히트맵일 때만 보임
            head.addWidget(b)
        head.addStretch(1)
        self.kind_group, self.kind_buttons = self._segmented(['강성 (%)', '두께 (mm)'], self._set_kind)
        for b in self.kind_buttons:
            head.addWidget(b)
        sp.addLayout(head)

        self.stack = QStackedWidget()
        self.stack.setStyleSheet('QStackedWidget, SheetCanvas, ResultView, ResultView > QWidget '
                                 f'{{background:{PANEL};}}')
        self.canvas = SheetCanvas()
        self.canvas.point_clicked.connect(self._select)
        self.result_view = ResultView()
        self.stack.addWidget(self.canvas)
        self.stack.addWidget(self.result_view)
        self.heat3d = Heat3DView() if Heat3DView is not None else None
        if self.heat3d is not None:
            self.stack.addWidget(self.heat3d)
        sp.addWidget(self.stack, 1)
        row.addWidget(sheet_panel, 1)

        right = QVBoxLayout()
        right.setSpacing(12)
        tiles = QGridLayout()
        tiles.setSpacing(10)
        self.tiles = {g: GradeTile(GRADE_TEXT[g], GRADE_COLOR[g])
                      for g in (PASS, REWORK, FAIL, MANUAL)}
        for n, t in enumerate(self.tiles.values()):
            tiles.addWidget(t, 0, n)
        right.addLayout(tiles)

        side = panel()
        side.setMinimumWidth(420)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(14, 10, 14, 12)
        sl.setSpacing(8)
        tabs = QHBoxLayout()
        self.tab_group, self.tab_buttons = self._segmented(['점 상세', '알람 이력'], self._set_tab)
        for b in self.tab_buttons:
            tabs.addWidget(b)
        tabs.addStretch(1)
        sl.addLayout(tabs)
        self.side_stack = QStackedWidget()
        self.side_text = QLabel()
        self.side_text.setWordWrap(True)
        self.side_text.setTextFormat(Qt.RichText)
        self.side_text.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.alarm_list = QLabel()
        self.alarm_list.setWordWrap(True)
        self.alarm_list.setTextFormat(Qt.RichText)
        self.alarm_list.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        alarm_scroll = QScrollArea()
        alarm_scroll.setWidgetResizable(True)
        alarm_scroll.setWidget(self.alarm_list)
        alarm_scroll.setStyleSheet(SCROLL_BG)
        side_scroll = QScrollArea()
        side_scroll.setWidgetResizable(True)
        side_scroll.setWidget(self.side_text)
        side_scroll.setStyleSheet(SCROLL_BG)
        side_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.side_scroll = side_scroll
        self.side_scale = 1.0       # 점 상세 글자 배율: 스크롤 없이 들어가게 (_fit_side)
        self.side_html = ''
        self.side_grow_t = None     # 한 단계 큰 글자가 들어가기 시작한 시각 (1초 넘게 그러면 키움)
        detail_page = QWidget()                 # 점 상세: 왼쪽 글, 오른쪽 그래프 2개 (위 · 아래)
        dl = QHBoxLayout(detail_page)
        dl.setContentsMargins(0, 0, 0, 0)
        dl.setSpacing(10)
        dl.addWidget(side_scroll, 4)
        graphs = QVBoxLayout()
        graphs.setSpacing(8)
        self.curve_plot = CurvePlot()
        self.stiff_plot = StiffPlot()
        graphs.addWidget(self.curve_plot, 1)
        graphs.addWidget(self.stiff_plot, 1)
        dl.addLayout(graphs, 5)
        self.side_stack.addWidget(detail_page)
        self.side_stack.addWidget(alarm_scroll)
        self.side_stack.setStyleSheet(f'QStackedWidget {{background:{PANEL};}}')
        sl.addWidget(self.side_stack, 1)
        side_foot = QHBoxLayout()           # 패널 맨 아래 왼쪽: 점 측정 표 · 소요시간 창
        side_foot.setSpacing(8)
        self.points_btn = QPushButton('점 측정')
        self.points_btn.setObjectName('small')
        self.points_btn.clicked.connect(self._toggle_points)
        self.times_btn = QPushButton('소요시간')
        self.times_btn.setObjectName('small')
        self.times_btn.clicked.connect(self._toggle_times)
        side_foot.addWidget(self.points_btn)
        side_foot.addWidget(self.times_btn)
        side_foot.addStretch(1)
        sl.addLayout(side_foot)
        right.addWidget(side, 1)
        row.addLayout(right, 1)
        lay.addLayout(row, 1)
        self._set_view(0)
        return body

    def _log_drawer(self):
        box = panel('drawer')
        lay = QVBoxLayout(box)
        lay.setContentsMargins(16, 6, 16, 6)
        lay.setSpacing(6)
        head = QHBoxLayout()
        head.setSpacing(6)
        self.log_toggle = QPushButton('▸ 로그')
        self.log_toggle.setObjectName('small')
        self.log_toggle.clicked.connect(self._toggle_log)
        head.addWidget(self.log_toggle)
        self.filter_group, self.filter_buttons = self._segmented(['전체', 'INFO', 'WARN', 'ERROR'],
                                                                 self._set_filter)
        for b in self.filter_buttons:
            b.setObjectName('chip')
            head.addWidget(b)
        self.log_last = label('', 14, MUTED)
        self.log_last.setMinimumWidth(10)
        self.log_last.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        head.addWidget(self.log_last, 1)
        self.robot_btn = QPushButton('로봇 상태')
        self.robot_btn.setObjectName('small')
        self.robot_btn.clicked.connect(self._toggle_robot)
        head.addWidget(self.robot_btn)
        self.judge_btn = QPushButton('판정 방법')
        self.judge_btn.setObjectName('small')
        self.judge_btn.clicked.connect(self._toggle_judge)
        head.addWidget(self.judge_btn)
        lay.addLayout(head)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(LOG_LINES)
        self.log_view.setFixedHeight(190)
        self.log_view.hide()
        lay.addWidget(self.log_view)
        return box

    def _bottom_bar(self):
        bar = panel('bottombar')
        lay = QVBoxLayout(bar)
        lay.setContentsMargins(16, 10, 16, 6)
        lay.setSpacing(4)
        foot = QHBoxLayout()
        foot.setSpacing(10)
        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        self.start_btn = QPushButton('작업 시작')
        self.start_btn.setObjectName('start')
        self.pause_btn = QPushButton('일시정지')
        self.pause_btn.setObjectName('pause')
        self.reset_btn = QPushButton('리셋')
        self.reset_btn.setObjectName('reset')
        self.estop_btn = QPushButton('비상정지')
        self.estop_btn.setObjectName('estop')
        for col, b in enumerate((self.start_btn, self.pause_btn, self.reset_btn, self.estop_btn)):
            b.setMinimumHeight(64)
            grid.addWidget(b, 0, col)
            grid.setColumnStretch(col, 4 if b is self.estop_btn else 3)
        self.start_btn.clicked.connect(self._start)
        self.pause_btn.clicked.connect(self._pause_or_resume)
        self.reset_btn.clicked.connect(self._reset)
        self.estop_btn.clicked.connect(self._estop)
        # 일시정지 · 오류 · 비상정지 때 작업자가 할 일 (guide.py)
        self.guide = QLabel()
        self.guide.setWordWrap(True)
        self.guide.setTextFormat(Qt.RichText)
        self.guide.hide()
        lay.addWidget(self.guide)
        lay.addLayout(grid)
        self.feedback = label('', 14, BAR_MUTED)
        self.feedback.setMinimumWidth(10)
        self.feedback.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.help_btn = QPushButton('도움말')
        self.help_btn.setObjectName('small')
        self.help_btn.clicked.connect(self._toggle_help)
        foot.addWidget(self.feedback, 1)
        # 도움말 왼쪽: 로봇 손끝 속도 · 툴(그리퍼) 외력 실시간 (글자만, 누르는 곳 아님)
        self.speed_text = QLabel()
        self.force_text = QLabel()
        for w, tip in ((self.speed_text, '로봇 손끝(TCP) 이동 속도 · 두산 get_current_velx (base 기준)'),
                       (self.force_text, '툴(그리퍼)이 받는 외력 크기 √(Fx²+Fy²+Fz²) · 두산 get_tool_force\n'
                                         '힘 센서 없이 관절 토크로 어림한 값이라 쉬고 있어도 몇 N 나올 수 있어요')):
            w.setTextFormat(Qt.RichText)
            w.setToolTip(tip)
            w.setMinimumWidth(150)
            foot.addWidget(w)
        foot.addSpacing(8)
        foot.addWidget(self.help_btn)
        lay.addLayout(foot)
        return bar

    def _popup_frame(self, title, width):
        frame = QFrame(self)
        frame.setObjectName('help')
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(16, 12, 16, 14)
        lay.setSpacing(10)
        head = QHBoxLayout()
        title_label = label(title, 17, TEXT, True)
        head.addWidget(title_label)
        head.addStretch(1)
        close = QPushButton('닫기')
        close.setObjectName('small')
        close.clicked.connect(frame.hide)
        head.addWidget(close)
        lay.addLayout(head)
        frame.setFixedWidth(width)
        frame.hide()
        return frame, lay, title_label

    def _help_popup(self):
        self.help, lay, _t = self._popup_frame('버튼 도움말', 460)
        for name, text in HELP_TEXT:
            color = RED if name == '비상정지' else TEXT
            w = QLabel(f'<b style="color:{color}">{name}</b><br>'
                       f'<span style="color:{MUTED}">{text}</span>')
            w.setWordWrap(True)
            lay.addWidget(w)

    def _points_popup(self):
        self.points, lay, self.points_title = self._popup_frame('점 측정', 760)
        self.table = QTableWidget(len(POINTS), len(POINT_COLUMNS))
        self.table.setHorizontalHeaderLabels(POINT_COLUMNS)
        self.table.verticalHeader().hide()
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setDefaultSectionSize(30)
        self.table.setFixedHeight(30 * 12 + 34)
        self.table.cellClicked.connect(lambda r, _c: self._select(self._row_key(r)))
        lay.addWidget(self.table)
        self.points_note = label('', 14, MUTED)
        self.points_note.setWordWrap(True)
        lay.addWidget(self.points_note)

    def _times_popup(self):
        self.times, lay, self.times_title = self._popup_frame('단계별 소요시간', 640)
        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)
        self.time_rows = []
        for k in range(1, 12):
            number = label(str(k), 14, MUTED)
            name = label(STEP_NAMES[k], 15, TEXT)
            bar = StepBar()
            value = label('', 15, TEXT)
            value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            value.setMinimumWidth(56)
            for col, w in enumerate((number, name, bar, value)):
                grid.addWidget(w, k - 1, col)
            self.time_rows.append((name, bar, value))
        grid.setColumnStretch(2, 1)
        lay.addLayout(grid)
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f'background:{LINE};')
        lay.addWidget(line)
        self.times_total = QLabel()
        self.times_total.setWordWrap(True)
        self.times_avg = QLabel()
        self.times_avg.setWordWrap(True)
        lay.addWidget(self.times_total)
        lay.addWidget(self.times_avg)

    def _robot_popup(self):
        self.motion = {}                      # 'speed_mm_s' · 'force_n' · 'fz_n' → (값, 받은 시각)
        self.robot_win, lay, _t = self._popup_frame('로봇 상태', 620)
        self.robot_age = label('', 14, MUTED)
        lay.addWidget(self.robot_age)
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(7)
        for col, text in enumerate(('관절', '각도', '토크', '')):
            grid.addWidget(label(text, 14, MUTED), 0, col)
        self.robot_rows = []
        for k, name in enumerate(JOINTS, start=1):
            angle = label('-', 16, TEXT)
            angle.setMinimumWidth(70)
            torque = label('-', 16, TEXT)
            torque.setMinimumWidth(80)
            bar = StepBar()
            grid.addWidget(label(name, 16, TEXT, True), k, 0)
            for col, w in enumerate((angle, torque, bar), start=1):
                grid.addWidget(w, k, col)
            self.robot_rows.append((angle, torque, bar))
        grid.setColumnStretch(3, 1)
        lay.addLayout(grid)
        self.torque_missing = label('', 14, AMBER)
        self.torque_missing.setWordWrap(True)
        self.torque_missing.hide()
        lay.addWidget(self.torque_missing)
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f'background:{LINE};')
        lay.addWidget(line)
        self.robot_extra = QLabel()
        self.robot_extra.setWordWrap(True)
        lay.addWidget(self.robot_extra)
        self.robot_note = label('토크 막대는 URDF 관절 토크 한계 대비예요 (J1 · J2 163, J3 96, '
                                'J4~J6 50 N·m · 70 %부터 주황, 90 %부터 빨강).', 13, MUTED)
        self.robot_note.setWordWrap(True)
        lay.addWidget(self.robot_note)
        self.robot_win.setToolTip('관절: /dsr01/joint_states (position rad → 도, effort N·m)\n'
                                  '그리퍼: /onrobot_joint_states')

    def _judge_popup(self):
        """판정 방법: 위 = 지금 보는 시트가 왜 그 등급인지, 아래 = 판정 순서 설명 (judge_help.py)."""
        self.judge_win, lay, self.judge_title = self._popup_frame('판정 방법', 780)
        self.judge_sheet = QLabel()
        self.judge_sheet.setWordWrap(True)
        self.judge_sheet.setTextFormat(Qt.RichText)
        self.judge_sheet.setStyleSheet(f'background:#F5F9FF;border:1px solid {LINE};'
                                       'border-radius:8px;padding:8px 12px;')
        lay.addWidget(self.judge_sheet)
        body = QLabel(method_html())
        body.setWordWrap(True)
        body.setTextFormat(Qt.RichText)
        body.setStyleSheet('background:white;padding:0 6px 0 0;')
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(body)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet(SCROLL_BG)
        scroll.setFixedHeight(560)
        lay.addWidget(scroll)

    def _refresh_judge(self):
        if not self.judge_win.isVisible():
            return
        rec = self.records.get(self.view_item)
        item = f' · 시트 #{self.view_item}' if rec else ''
        self.judge_sheet.setText(f'<b style="font-size:16px;color:{TEXT}">지금 보는 시트{item}</b>'
                                 + sheet_html(rec))

    # ================================================================ 팝업
    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.side_html:
            QTimer.singleShot(0, lambda: self._fit_side(self.side_html, force=True))
        for frame in self.popups:
            if frame.isVisible():
                self._place(frame)

    def _place(self, frame):
        frame.adjustSize()
        drawer = self.findChild(QFrame, 'drawer')
        y = drawer.y() - frame.height() - 8 if drawer else self.height() - frame.height()
        frame.move(self.width() - frame.width() - 16, max(8, y))

    def _toggle(self, frame):
        for other in self.popups:
            if other is not frame:
                other.hide()
        if frame.isVisible():
            frame.hide()
        else:
            self._place(frame)
            frame.show()
            frame.raise_()

    def _toggle_help(self):
        self._toggle(self.help)

    def _toggle_points(self):
        self._refresh_points()
        self._toggle(self.points)

    def _toggle_times(self):
        self._toggle(self.times)
        self._refresh_times()

    def _toggle_robot(self):
        self._toggle(self.robot_win)
        self._refresh_robot()

    def _toggle_judge(self):
        self._toggle(self.judge_win)
        self._refresh_judge()
        if self.judge_win.isVisible():
            self._place(self.judge_win)

    def _toggle_log(self):
        show = not self.log_view.isVisible()
        self.log_view.setVisible(show)
        self.log_toggle.setText('▾ 로그' if show else '▸ 로그')
        QTimer.singleShot(0, lambda: [self._place(f) for f in self.popups if f.isVisible()])

    # ================================================================ 버튼
    def _call(self, name, fn):
        ok, message = fn()
        self.feedback.setText(message)
        self.feedback.setStyleSheet(f'color:{BAR_MUTED if ok else BAR_ERR};font-size:14px;')
        self.log(INFO if ok else ERR, '명령', f'{name} → {"성공" if ok else "실패"}: {message}')
        return ok

    def _start(self):
        if not self.run_open and self.cell['state'] == READY:
            self._new_run()
        self._call('작업 시작', self.backend.start)

    def _pause_or_resume(self):
        if self.cell['state'] == PAUSED:
            step, item = self.cell['step'], self.cell['item_id']
            if not self._call('재개', self.backend.resume):
                # 예: 로봇이 시트를 들고 있음 · 시트가 이미 검사대 위 (task_manager가 이유를 줌)
                QMessageBox.warning(self, '재개할 수 없어요', self.feedback.text())
            elif step in (4, 5, 6) and item in self.records:
                # 측정(inspect)은 재개하면 홈을 거쳐 1번 점부터 다시 잽니다 (계약서)
                self._restart_inspect(self.records[item], '재개')
        else:
            self._call('일시정지', self.backend.pause)

    def _restart_inspect(self, rec, why):
        """
        측정(inspect)을 처음부터 다시 함: 이 시트의 화면 측정값을 버립니다 (DB 점은 discarded=1로 남김).

        판정이 이미 왔으면 측정이 끝난 것이므로 그대로 둡니다.
        """
        if rec['result'] or not (rec['measured'] or rec['extras']):
            return
        rec.update(measured={}, extras=[], check9={}, curves={})
        self.live_buf = None
        self.db.discard(rec['item'])
        self.current_pos = self.current_msg = self.live_msg = None
        self.log(INFO, '측정', f"시트 #{rec['item']} {why}: 1번 점부터 다시 재요 (이전 측정값은 버림)")
        if rec['item'] == self.view_item:
            self._refresh_view()

    def _reset(self):
        answer = QMessageBox.question(
            self, '리셋', '리셋할까요?\n시트는 투입대 그 칸(또는 등급 칸)에, 펜은 펜꽂이에 놓았는지 확인하세요.\n'
            '알람을 지우고 홈으로 간 뒤 대기하고, 시작하면 그 시트를 1단계부터 다시 '
            '검사합니다.')
        if answer == QMessageBox.Yes and self._call('리셋', self.backend.reset):
            # task_manager는 홈에 닿을 때까지 상태를 그대로 둡니다. 그동안 재개 · 리셋을 막습니다
            self.resetting = self.cell['state'] in (PAUSED, ERROR, ESTOP)
            self._apply_buttons()

    def _estop(self):
        self._call('비상정지', self.backend.emergency_stop)
        self.resetting = False              # 홈 이동 중이었으면 그 자리에서 멈춤
        self._apply_buttons()

    def _logout(self):
        if self.cell['state'] != READY:
            self.feedback.setText('로봇 작동 중에는 로그아웃할 수 없습니다')
            return
        for frame in self.popups:
            frame.hide()
        self.log(INFO, '접속', f'{self.user} 로그아웃')
        self.logout.emit()

    def on_login(self, user):
        self.user = user
        self.log(INFO, '접속', f'{user} 로그인')

    def _set_view(self, i):
        self.view = i
        for b in self.kind_buttons + self.dim_buttons:
            b.setVisible(i == 1)
        mpl3d = i == 1 and self.dim and self.heat3d is not None
        self.stack.setCurrentIndex(1 if i == 2 else 2 if mpl3d else 0)
        self.canvas.mode = ('3d' if self.dim else 'image') if i == 1 else 'press'
        self._refresh_canvas()

    def _set_dim(self, i):
        """히트맵 2D (그림) / 3D (곡면, 끌어서 돌리기)."""
        self.dim = i
        self._set_view(self.view)

    def _set_kind(self, i):
        self.kind = i
        self._refresh_canvas()

    def _set_tab(self, i):
        self.tab_buttons[i].setChecked(True)
        self.side_stack.setCurrentIndex(i)

    def _set_filter(self, i):
        self.log_level = None if i == 0 else i - 1
        self.log_view.clear()
        shown = [e for e in self.logs if self.log_level is None or e[1] == self.log_level]
        for e in shown[-LOG_LINES:]:
            self.log_view.appendHtml(self._log_html(e))

    def _select(self, key):
        """점 고르기. key = PRESS27 점 번호(0부터) 또는 CHECK9 이름표 (예: '11-3')."""
        self.canvas.selected = key
        self.canvas.update()
        if self.view == 1 and self.dim:
            self._refresh_canvas()              # 3D에도 고른 점 표시
        self._set_tab(0)
        self._refresh_side()
        row = self._key_row(key)
        if row is not None:
            self.table.selectRow(row)

    def _key_row(self, key):
        """점 측정 표의 줄: 27점 다음에 CHECK9 점이 누른 순서대로."""
        if isinstance(key, int):
            return key
        rec = self.records.get(self.view_item)
        labels = [e['label'] for e in rec['extras']] if rec else []
        return len(POINTS) + labels.index(key) if key in labels else None

    def _row_key(self, row):
        if row < len(POINTS):
            return row
        rec = self.records.get(self.view_item)
        extras = rec['extras'] if rec else []
        return extras[row - len(POINTS)]['label'] if row - len(POINTS) < len(extras) else None

    def _view_sheet(self, item):
        if item not in self.records:
            return
        self.view_item = item
        self.follow = item == self.live_item
        self._rebuild_chips()
        self._refresh_view()

    # ================================================================ 작업 (run)
    @staticmethod
    def _counts(s):
        return (s['count_pass'], s['count_rework'], s['count_fail'], s['count_manual'])

    def _new_run(self, joined=False):
        """
        새 작업 시작: 화면의 시트 이력, 로그, 알람 이력을 비우고 DB에 새 작업을 엽니다.

        joined = 이미 돌고 있는 셀에 HMI가 (다시) 붙은 경우 (EX-12).
        """
        self.records.clear()
        self.alarms.clear()
        self.logs.clear()
        self.log_view.clear()
        self.live_item = self.view_item = 0
        self.follow = True
        self.canvas.selected = None
        self.current_pos = self.current_msg = self.live_msg = None
        self.cur_step = None
        self.accum_ms = 0
        self.clock.invalidate()
        self.db.start_run(self.user)
        self.run_open, self.run_started = True, joined
        what = '돌고 있는 셀에 연결' if joined else '새 작업 시작'
        self.log(INFO, '상태', f'{what} (작업 기록 #{self.db.run_id or "-"})')
        self._rebuild_chips()
        self._refresh_alarms()
        self._refresh_view()

    def _close_run(self):
        done = sum(1 for r in self.records.values() if r['done'])
        self.log(INFO, '상태', f'작업 종료 · 이번 작업 {done}장')
        self.db.end_run(done)
        self.run_open = False

    def _rec(self, item):
        if item not in self.records:
            self.records[item] = new_record(item)
            if self.follow or not self.view_item:
                self.view_item = item
            self._rebuild_chips()
        return self.records[item]

    def _finish(self, item, grade):
        rec = self.records.get(item)
        if rec is None:
            return
        rec['done'], rec['finished'] = True, time.time()
        rec['grade'] = rec['result']['grade'] if rec['result'] else grade
        self.db.sheet_finished(item, rec['grade'])
        times = self._times(rec)
        self.db.sheet_times(item, [round(times.get(k, -1.0), 2) for k in range(1, 12)],
                            round(sum(times.values()), 2))
        g = GRADE_TEXT.get(rec['grade'], '-')
        self.log(INFO, '투입·배출', f'배출 완료 · 시트 #{item} · {g}')
        self._rebuild_chips()
        if item == self.view_item:
            self._refresh_banner()
            self._refresh_times()

    # ================================================================ 백엔드 이벤트
    def on_state(self, s):
        self.last_rx = time.monotonic()
        if 'stamp' in s:
            ms = max(0.0, (time.time() - s['stamp']) * 1000)
            self.latency = ms if self.latency is None else self.latency * 0.7 + ms * 0.3
        prev, new = self.cell, s['state']
        self._track_step(s)
        if self.resetting and (new == READY or new != prev['state']):
            self.resetting = False          # 홈 도착(READY), 또는 홈 이동 중 비상정지 · 실패

        counts = self._counts(s)
        if sum(counts) > sum(self.prev_counts):
            grade = next((g for g in range(4) if counts[g] > self.prev_counts[g]), None)
            self._finish(self.live_item, grade)
        self.prev_counts = counts

        if not self.run_open and new != READY and s['item_id']:
            self._new_run(joined=True)          # HMI를 셀이 도는 중에 켰을 때 (EX-12)
        if s['item_id'] and s['item_id'] != self.live_item and self.run_open:
            self.live_item = s['item_id']
            rec = self._rec(self.live_item)
            rec['slot'] = s['slot']
            self.db.sheet_started(self.live_item, s['slot'])
            if self.follow:
                self.view_item = self.live_item
            self._rebuild_chips()
            self._refresh_view()

        if prev['state'] != new:
            self.log(ERR if new in (ERROR, ESTOP) else INFO, '상태',
                     f"{STATE_TEXT[prev['state']]} → {STATE_TEXT[new]}")
        step_changed = s['step'] and (s['step'] != prev['step'] or s['item_id'] != prev['item_id'])
        if step_changed:
            self.log(INFO, '단계', f"{s['step']}. {s['step_name']} · 시트 #{s['item_id']}")
            if s['step'] == 1:
                self.log(INFO, '투입·배출', f"투입 시작 · {s['slot']}번 칸 · 시트 #{s['item_id']}")
            elif s['step'] == 10:
                self.log(INFO, '투입·배출', f"배출 시작 · 시트 #{s['item_id']}")

        if prev['state'] == RUNNING and new != RUNNING and self.clock.isValid():
            self.accum_ms += self.clock.elapsed()
        if new == RUNNING and (prev['state'] != RUNNING or not self.clock.isValid()):
            self.clock.restart()
        self.cell = s

        if self.run_open and new == RUNNING:
            self.run_started = True
        # 시작 응답을 기다리는 동안 오는 READY에는 닫지 않습니다 (실제 셀은 응답이 늦게 옴)
        if self.run_open and self.run_started and new == READY:
            rec = self.records.get(self.live_item)
            if rec is None or rec['done']:
                self._close_run()

        self.lamp.set_state(LAMP_COLOR[new], new in (ERROR, ESTOP))
        self.state_text.setText(STATE_TEXT[new])
        self.state_text.setStyleSheet(
            f'color:{STATE_COLOR_BAR[new]};font-size:17px;font-weight:bold;')
        self.stages.set_step(s['step'], new)
        self.canvas.set_moving(new == RUNNING)     # 측정 중인 점이 깜빡임 (작동 중일 때만)
        self.count.setText(f'작업 <b style="font-size:20px">{sum(counts)}</b>장')
        for g, n in zip((PASS, REWORK, FAIL, MANUAL), counts):
            self.tiles[g].set_count(n)
        if s['step'] == 5 and s['item_id'] and s.get('detail') != prev.get('detail'):
            self._check9_found(self._rec(s['item_id']), s.get('detail') or '')
        if s['step'] not in (4, 5, 6) and self.current_pos is not None:
            self.current_pos = None
            self._refresh_canvas()
        elif step_changed and (s['step'] == 4 or prev['step'] == 4):
            self._refresh_canvas()
        elif s.get('detail') != prev.get('detail') and 5 in (s['step'], prev['step']):
            self._refresh_canvas()          # CHECK9: 다음 점 · 의심 · 이상 색
        self._refresh_strip()
        self._apply_buttons()
        self._update_clock()
        self._refresh_link()
        self._refresh_side()
        self._refresh_times()

    def on_live(self, m):
        """/inspection/live: 지금 누르는 점의 힘 · 깊이. 점 상세가 실시간으로 바뀝니다."""
        if m['item_id'] != self.live_item:
            return
        new_point = not self._same_point(self.live_msg, m)
        now = time.monotonic()
        self.live_msg = dict(m, rx=now)
        self._rec(m['item_id'])                     # 시트 기록이 없으면 만듦
        if new_point or self.live_buf is None:
            name = self._live_items(m)[0][1].split(' · ')[-1]       # '7번' · '11-3'
            self.live_buf = {'item': m['item_id'], 'msg': m, 'name': name,
                             'group': self._group(m), 'samples': []}
        add_sample(self.live_buf['samples'], now, max(0.0, m['depth_mm']), m['force_n'])
        if m['item_id'] == self.view_item:
            if new_point:
                self._refresh_canvas()              # 누르는 위치 표시를 새 점으로
            self._refresh_side()

    @staticmethod
    def _group(m):
        """가장자리 · 안쪽 그룹 (CHECK9는 출발 PRESS27 점의 그룹)."""
        n = m['point_idx'] if m['kind'] == PRESS27 and m['point_idx'] > 0 else m['zone']
        return 'EDGE' if 1 <= n <= len(POINTS) and POINTS[n - 1][2] else 'INNER'

    def _refresh_plots(self):
        """
        옆 그래프 2개 (같은 점): 위 = 힘-깊이 곡선, 아래 = 실시간 강성 (접촉 뒤 시간축).

        지금 누르는 점이 있으면 그 점(실시간), 없으면 고른 점 · 마지막 점. 회색 = 같은 그룹 다른 점.
        """
        rec = self.records.get(self.view_item)
        curves = rec['curves'] if rec else {}
        buf = self.live_buf if (self.live_buf and self._live_now() is not None
                                and self.live_buf['item'] == self.view_item) else None
        sel = self.canvas.selected
        if buf is not None:
            cur, group, live, what = buf['samples'], buf['group'], True, f"{buf['name']} 측정 중"
        elif curves:
            c = curves[sel] if sel in curves else list(curves.values())[-1]
            cur, group, live = c['samples'], c['group'], False
            what = c['label'] + (' (선택한 점)' if sel in curves else ' (마지막 점)')
        else:
            cur, group, live, what = [], None, False, ''
        refs = [c['samples'] for c in curves.values()
                if c['group'] == group and c['samples'] is not cur]
        tail = f' · {what}' if what else ''
        self.curve_plot.set_data(cur, refs, '힘-깊이 곡선' + tail, live)
        sub = {'EDGE': '회색 = 가장자리 그룹', 'INNER': '회색 = 안쪽 그룹'}.get(group, '')
        self.stiff_plot.set_data(cur, refs, '실시간 강성' + tail, live, sub)

    @staticmethod
    def _same_point(a, b):
        """같은 시트의 같은 점인가 (PRESS27은 번호, 그 밖은 좌표 1 mm 안)."""
        if not a or not b or a['item_id'] != b['item_id'] or a['kind'] != b['kind']:
            return False
        if a['kind'] == PRESS27 and a['point_idx'] > 0:
            return a['point_idx'] == b['point_idx']
        return abs(a['x_mm'] - b['x_mm']) < 1 and abs(a['y_mm'] - b['y_mm']) < 1

    def _live_now(self):
        """아직 끝나지 않은 누름의 실시간 값. LIVE_STALE_S 동안 안 오면(일시정지 등) 없음."""
        lv = self.live_msg
        if lv is None or time.monotonic() - lv['rx'] > LIVE_STALE_S:
            return None
        return lv

    def _live_items(self, lv):
        """측정 중인 점의 표: 종류 · 좌표 · 힘(목표 대비) · 누른 깊이."""
        if lv['kind'] == PRESS27:
            kind = f"27점 누름 · {lv['point_idx']}번"
        else:
            rec = self.records.get(lv['item_id'])
            label = check9_label(rec['extras'] if rec else [], lv['zone'], lv['x_mm'], lv['y_mm'])
            kind = f'3×3 확인 · {label}'
        force = lv['force_n']
        bar = min(1.0, force / LIVE_TARGET_N)
        meter = (f'<span style="color:{BLUE}">{"■" * round(bar * 10)}</span>'
                 f'<span style="color:#D9DEE7">{"■" * (10 - round(bar * 10))}</span>')
        depth = (f"{lv['depth_mm']:.1f} mm" if lv['depth_mm'] > 0
                 else f'<span style="color:{MUTED}">접촉 전 (내려가는 중)</span>')
        return [('종류', kind), ('좌표', f"({lv['x_mm']:.0f}, {lv['y_mm']:.0f})"),
                ('힘', f'{force:.1f} N &nbsp;{meter} '
                      f'<span style="color:{MUTED}">/ {LIVE_TARGET_N:.0f} N</span>'),
                ('깊이', depth)]

    def on_point(self, m):
        rec = self._rec(m['item_id'])
        if (m['kind'] == PRESS27 and m['point_idx'] == 1
                and (rec['extras'] or any(i > 0 for i in rec['measured']))):
            # 1번 점이 다시 옴 = 측정을 처음부터 다시 함 (다른 곳에서 재개한 경우 등)
            self._restart_inspect(rec, '측정 재시작')
        if m['kind'] == PRESS27 and m['point_idx'] > 0:
            rec['measured'][m['point_idx'] - 1] = m
        else:
            m = self._add_extra(rec, m)
        self.current_pos = (m['x_mm'], m['y_mm'])
        self.current_msg = m
        buf = self.live_buf
        if buf is not None and self._same_point(buf['msg'], m):
            key = m['point_idx'] - 1 if m['kind'] == PRESS27 and m['point_idx'] > 0 else m['label']
            name = f"{m['point_idx']}번" if isinstance(key, int) else m['label']
            rec['curves'][key] = {'label': name, 'group': buf['group'],
                                  'samples': buf['samples'], 'ok': m['ok']}
            self.live_buf = None
        if self._same_point(self.live_msg, m):
            self.live_msg = None            # 누름이 끝남: 실시간 값 대신 최종값
        self.db.point(m)
        if not m['ok']:
            where = (f"{m['point_idx']}번 점" if m['point_idx'] > 0
                     else f"({m['x_mm']:.0f}, {m['y_mm']:.0f})")
            self.log(WARN, '측정', f"시트 #{m['item_id']} {where} 측정 실패 (ok = false)")
        if m['item_id'] == self.view_item:
            self._refresh_canvas()
            self._refresh_side()
            self._refresh_points()

    @staticmethod
    def _add_extra(rec, m):
        """
        CHECK9 점을 저장하고 이름표를 붙입니다: 'n-k' = n번 점(zone) 둘레에서 k번째로 누른 점.

        같은 자리를 다시 누른 값(실패한 점 재측정)은 새 점을 만들지 않고 값만 바꿉니다.
        """
        zone = m['zone']
        for e in rec['extras']:
            if (e['zone'] == zone and abs(e['x_mm'] - m['x_mm']) < 1
                    and abs(e['y_mm'] - m['y_mm']) < 1):
                e.update(m)
                return e
        n = sum(1 for e in rec['extras'] if e['zone'] == zone) + 1
        e = dict(m, label=f'{zone}-{n}' if zone > 0 else f'추가-{n}')
        rec['extras'].append(e)
        return e

    def on_judged(self, r):
        """측정이 끝나는 순간의 판정. 문제 구역의 점(flagged_points)이 등급 색으로 바뀝니다."""
        rec = self._rec(r['item_id'])
        if rec['final']:
            return                                         # 최종본이 먼저 왔으면 무시
        rec['result'] = r
        self.db.result(r)
        text = f"시트 #{r['item_id']} {GRADE_TEXT[r['grade']]} · {DEFECT_TEXT[r['defect_type']]}"
        if (r['defect_type'] and math.isfinite(r['defect_x_mm'])
                and math.isfinite(r['defect_y_mm'])):
            text += f" ({r['defect_x_mm']:.0f}, {r['defect_y_mm']:.0f})"
        if r.get('note'):
            text += f" · {r['note']}"
        self.log(WARN if r['grade'] == MANUAL else INFO, '판정', text)
        if r['item_id'] == self.view_item:
            self._refresh_view()

    def on_result(self, r):
        """11단계가 끝난 최종 기록. 판정을 덮어쓰고 단계 시간 · 히트맵 그림을 저장합니다."""
        rec = self._rec(r['item_id'])
        if not rec['result']:                              # judged를 못 받은 경우
            self.log(INFO, '판정', f"시트 #{r['item_id']} {GRADE_TEXT[r['grade']]} · "
                     f"{DEFECT_TEXT[r['defect_type']]}")
        rec['result'], rec['final'] = r, True
        self.db.result(r)
        for k, v in enumerate(r.get('step_times') or [], start=1):
            if v > 0:
                rec['robot_times'][k] = float(v)
        for kind, values in ((STIFFNESS, r['stiffness_map']), (THICKNESS, r['thickness_map'])):
            # 파일로만 저장합니다. 화면은 볼 때 값으로 다시 그림 (시트마다 그림을 쥐고 있지 않음)
            self.db.heatmap(r['item_id'], kind, render_heatmap(values, kind))
        if r['item_id'] == self.view_item:
            self._refresh_view()

    def on_joints(self, m):
        """/dsr01/joint_states. 자주 오므로 저장만 하고 화면은 0.25초마다 갱신합니다."""
        prev = self.joint_msg
        self.joint_msg, self.joint_rx = m, time.monotonic()
        vel = m.get('velocity') or []
        if len(vel) >= 6:
            self.joint_moving = any(abs(v) > 0.01 for v in vel[:6])
        elif prev is not None:                         # velocity가 없으면 위치 변화로 판단
            self.joint_moving = any(abs(a - b) > 0.0005 for a, b in
                                    zip(self._joint_values(m)[0], self._joint_values(prev)[0]))

    def on_motion(self, m):
        """손끝 속도 · 툴 외력 (실제 셀 5 Hz, 데모 10 Hz). 아래 바 도움말 왼쪽에 바로 적습니다."""
        now = time.monotonic()
        for k, v in m.items():
            self.motion[k] = (v, now)
        self._refresh_motion()

    def _motion_value(self, key):
        v = self.motion.get(key)
        return v[0] if v is not None and time.monotonic() - v[1] < MOTION_STALE_S else None

    def _refresh_motion(self):
        speed, force, fz = (self._motion_value(k) for k in ('speed_mm_s', 'force_n', 'fz_n'))

        def readout(name, value, extra=''):
            color = BAR_TEXT if value != '-' else BAR_MUTED
            return (f'<span style="color:{BAR_MUTED};font-size:14px">{name}</span> '
                    f'<b style="color:{color};font-size:17px">{value}</b>{extra}')

        self.speed_text.setText(readout('속도', speed_text(speed)))
        fz_note = (f' <span style="color:{BAR_MUTED};font-size:13px">(Fz {fz:+.1f})</span>'
                   if force is not None and fz is not None else '')
        self.force_text.setText(readout('외력', force_text(force), fz_note))

    def on_gripper(self, m):
        """/onrobot_joint_states."""
        self.grip_msg, self.grip_rx = m, time.monotonic()

    def on_alarm(self, a):
        if a is None:
            open_ = [x for x in self.alarms if not x['resolved']]
            for x in open_:
                x['resolved'] = True
            if open_:
                self.log(INFO, '알람', f'리셋으로 알람 {len(open_)}건을 해제했습니다')
        else:
            a = dict(a, resolved=a['level'] != ERR)
            self.alarms.append(a)
            self.db.alarm(a)
            sheet = f" (시트 #{a['item_id']})" if a['item_id'] else ''
            self.log(a['level'], '알람', f"{a['code']} {a['message']}{sheet}")
            if a['level'] == ERR:
                self.resetting = False      # 리셋 실패(홈 이동 안 됨) · 비상정지
                self._apply_buttons()
                self._set_tab(1)
        self._refresh_alarms()
        self._refresh_guide()

    def on_sheet_cleared(self, item):
        rec = self.records.get(item)
        if rec is not None:
            rec.update(measured={}, extras=[], result=None, final=False, curves={},
                       done=False, grade=None)
            rec['step_times'].clear()       # 리셋: task_manager가 그 시트를 1단계부터 다시 하므로
            rec['robot_times'].clear()
        self.db.discard(item)
        self.current_pos = None
        self.cur_step = None
        self.log(INFO, '상태', f'시트 #{item} 측정값을 버리고 다시 검사합니다')
        if item == self.view_item:
            self._refresh_view()

    # ================================================================ 로그
    def log(self, level, category, text):
        e = (time.time(), level, category, text)
        self.logs.append(e)
        self.db.log(*e)
        if self.log_level is None or level == self.log_level:
            self.log_view.appendHtml(self._log_html(e))
        stamp = time.strftime('%H:%M:%S', time.localtime(e[0]))
        self.log_last.setText(f'{stamp}  [{LEVEL_NAME[level]}] {category} · {text}')
        color = LEVEL_TEXT_COLOR[level] if level else MUTED
        self.log_last.setStyleSheet(f'color:{color};font-size:14px;')

    @staticmethod
    def _log_html(e):
        stamp, level, category, text = e
        t = time.strftime('%H:%M:%S', time.localtime(stamp))
        color = LEVEL_TEXT_COLOR[level]
        safe = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return (f'<span style="color:{MUTED}">{t}</span>&nbsp;&nbsp;'
                f'<span style="color:{color}">[{LEVEL_NAME[level]}]</span>&nbsp;'
                f'<span style="color:{MUTED}">{category}</span>&nbsp;·&nbsp;'
                f'<span style="color:{TEXT}">{safe}</span>')

    # ================================================================ 화면 갱신
    def _on_tick(self):
        lost = time.monotonic() - self.last_rx > LINK_TIMEOUT
        if lost == self.link_ok:
            self.link_ok = not lost
            if lost:
                self.log(WARN, '통신', f'연결 끊김 · {LINK_TIMEOUT:.0f}초 동안 /cell/state 수신 없음')
            else:
                self.log(INFO, '통신', '연결 복구')
            self._apply_buttons()
            self._refresh_strip()
        self._refresh_link()
        self._update_clock()
        if self.live_msg is not None and self._live_now() is None:
            self.live_msg = None                    # 실시간 값이 끊김 (일시정지 · 오류 등)
            self.live_buf = None                    # 누르다 만 곡선은 버림 (재개하면 다시 잼)
            self._refresh_side()
            self._refresh_canvas()
        if self.times.isVisible() and self.view_item == self.live_item:
            self._refresh_times()
        if self.robot_win.isVisible():
            self._refresh_robot()
        self._refresh_motion()                      # 끊기면 '-'
        if self.side_grow_t is not None:            # 글이 짧아진 채 그대로면 여기서 키움
            self._fit_side(self.side_html, again=True)

    def _apply_buttons(self):
        st, ok = self.cell['state'], self.link_ok
        self.start_btn.setEnabled(ok and st == READY)
        homing = self.resetting
        self.pause_btn.setEnabled(ok and st in (RUNNING, PAUSED) and not homing)
        self.pause_btn.setText('재개' if st == PAUSED else '일시정지')
        self.reset_btn.setEnabled(ok and st in (PAUSED, ERROR, ESTOP) and not homing)
        tip = '리셋: 홈으로 가는 중이에요. 끝나면 작업 시작을 누르세요' if homing else ''
        self.pause_btn.setToolTip(tip)
        self.reset_btn.setToolTip(tip)
        self._refresh_guide()
        self.logout_btn.setEnabled(st == READY)
        self.logout_btn.setToolTip('' if st == READY else '로봇 작동 중에는 로그아웃할 수 없습니다')

    def _refresh_guide(self):
        s = self.cell
        open_ = [a for a in self.alarms if not a['resolved']]
        alarm = open_[-1]['message'] if open_ else ''
        g = guide(s['state'], s.get('step') or 0, s.get('slot') or 0, alarm)
        self.guide.setVisible(g is not None)
        if g is None:
            return
        title, text = g
        color = AMBER if s['state'] == PAUSED else RED
        body = ' '.join(text.split('\n'))          # 제목 다음에만 줄바꿈, 본문은 한 줄 (\n은 공백으로)
        self.guide.setText(f'<b style="color:{color}">{title}</b><br>'
                           f'<span style="color:{TEXT}">{body}</span>')
        self.guide.setStyleSheet(f'background:white;border:2px solid {color};border-radius:8px;'
                                 'padding:8px 12px;font-size:16px;')

    def _refresh_link(self):
        if self.link_ok:
            ms = f' · {self.latency:.0f} ms' if self.latency is not None else ''
            text, fg, bg, border = f'연결됨{ms}', '#86EFAC', '#14532D', '#22C55E'
        else:
            gap = time.monotonic() - self.last_rx
            text, fg, bg, border = f'연결 끊김 · {gap:.0f}초', '#FFFFFF', '#B91C1C', '#EF4444'
        self.link.setText(text)
        self.link.setStyleSheet(f'color:{fg};background:{bg};border:1px solid {border};'
                                'border-radius:12px;padding:3px 10px;font-size:15px;'
                                'font-weight:bold;')

    def _refresh_strip(self):
        s = self.cell
        if s['item_id']:
            step = f"{s['step']}. {s['step_name']}" if s['step'] else '대기'
            slot = f" · {s['slot']}번 칸" if s['slot'] else ''
            self.item_text.setText(f"시트 #{s['item_id']}{slot} · {step}   ")
        else:
            self.item_text.setText('')
        if self.link_ok:
            self.detail_text.setText(s['detail'])
            self.detail_text.setStyleSheet(f'color:{TEXT};font-size:17px;font-weight:bold;')
        else:
            self.detail_text.setText('로봇과 연결이 끊겼습니다. 화면 비상정지가 전달되지 않을 수 있으니 '
                                     '컨트롤러의 비상정지 버튼을 사용하세요.')
            self.detail_text.setStyleSheet(f'color:{RED};font-size:17px;font-weight:bold;')

    def _update_clock(self):
        running = self.cell['state'] == RUNNING and self.clock.isValid()
        sec = (self.accum_ms + (self.clock.elapsed() if running else 0)) // 1000
        self.elapsed.setText(f'경과 <b style="font-family:monospace;font-size:18px">'
                             f'{sec // 60:02d}:{sec % 60:02d}</b>')

    def _rebuild_chips(self):
        while self.chip_lay.count():
            w = self.chip_lay.takeAt(0).widget()
            if w:
                w.hide()
                w.deleteLater()
        if not self.records:
            self.chip_lay.addWidget(label('작업을 시작하면 검사한 시트가 여기에 쌓여요', 15, MUTED))
        for item, rec in self.records.items():
            viewed = item == self.view_item
            if rec['done']:
                b = QPushButton(f'#{item}')
                b.setIcon(dot_icon(GRADE_COLOR.get(rec['grade'], MUTED)))
                b.setToolTip(f"{GRADE_TEXT.get(rec['grade'], '-')} · "
                             f"{time.strftime('%H:%M:%S', time.localtime(rec['finished']))} 완료")
                border = f'2px solid {BLUE}' if viewed else f'1px solid {LINE}'
                fg = TEXT
            else:
                b = QPushButton(f'#{item} 작업 중' if item == self.live_item else f'#{item} 다시 검사 대기')
                border = f'2px solid {BLUE}' if viewed else f'1px dashed {BLUE}'
                fg = BLUE_TEXT
            bg = BLUE_DIM if viewed else PANEL2
            b.setStyleSheet(f'QPushButton{{background:{bg};border:{border};'
                            f'border-radius:7px;padding:3px 12px;color:{fg};font-size:15px;}}')
            b.setMinimumHeight(34)
            b.clicked.connect(partial(self._view_sheet, item))
            self.chip_lay.addWidget(b)
        self.chip_lay.addStretch(1)
        QTimer.singleShot(0, lambda: self.chip_area.horizontalScrollBar().setValue(
            self.chip_area.horizontalScrollBar().maximum() if self.follow else
            self.chip_area.horizontalScrollBar().value()))

    def _refresh_banner(self):
        rec = self.records.get(self.view_item)
        past = rec is not None and self.view_item != self.live_item
        self.banner.setVisible(past)
        if past:
            g = GRADE_TEXT.get(rec['grade'], '판정 전')
            when = time.strftime('%H:%M:%S', time.localtime(rec['finished'])) + ' 완료' \
                if rec['finished'] else '미완료'
            self.banner_text.setText(f'지난 시트 보기 · 시트 #{self.view_item} · {g} · {when}')

    def _refresh_view(self):
        rec = self.records.get(self.view_item)
        self.canvas.rec = rec
        self.result_view.set_result(rec['result'] if rec else None)
        self._refresh_banner()
        self._refresh_canvas()
        self._refresh_side()
        self._refresh_points()
        self._refresh_times()

    def _pressing(self, rec):
        """PRESS27 단계에서 지금 누르는 점: 아직 안 잰 첫 점 (점은 1번부터 차례로 잽니다)."""
        if not rec or self.cell['step'] != 4 or self.cell['item_id'] != self.view_item:
            return None
        return next((i for i in range(len(POINTS)) if i not in rec['measured']), None)

    CHECK9_FOUND = re.compile(r'(의심|이상|작은 기공|정상|애매) (\d+(?:, \d+)*)')

    def _check9_found(self, rec, detail):
        """
        CHECK9 진행 설명 끝의 지금까지 결과를 점 색으로 기억합니다.

        검사 노드가 'CHECK9 #16 누르는 중 (425.0, 46.5) · 의심 16, 22 · 이상 15'처럼 매번
        누적해서 보내므로 /cell/state 한 번을 놓쳐도 됩니다. 판정이 오면 판정 색이 이깁니다.
        """
        found = {}
        for kind, nums in self.CHECK9_FOUND.findall(detail):
            for n in nums.split(', '):
                if kind == '의심':
                    found.setdefault(int(n), kind)
                else:
                    found[int(n)] = kind
        if found:
            rec['check9'].update(found)

    CHECK9_NOW = re.compile(r'CHECK9 #(\d+) 누르는 중 \((-?[\d.]+), (-?[\d.]+)\)')

    def _pressing_check9(self, rec):
        """
        CHECK9 단계에서 지금 누르는 점: (x, y, 이름표), 모르면 None.

        검사 노드가 점을 누르기 시작할 때 진행 설명(detail)을
        'CHECK9 #15 누르는 중 (485.0, -25.5)'으로 보냅니다. /inspection/point는 다 잰 점이라
        그것만으로는 방금 잰 점(15-3)이 보입니다.
        """
        if not rec or self.cell['step'] != 5 or self.cell['item_id'] != self.view_item:
            return None
        found = self.CHECK9_NOW.search(self.cell.get('detail') or '')
        if not found:
            return None
        zone, x, y = int(found[1]), float(found[2]), float(found[3])
        return x, y, check9_label(rec['extras'], zone, x, y)

    def _heat_placeholder(self, rec):
        """히트맵이 비었을 때 안내. 두께가 전부 NaN이면 기다려도 안 나오므로 이유를 알려 줍니다."""
        if self.kind == STIFFNESS:
            return '측정값이 모이면 히트맵이 나와요\n강성은 10번째 점부터 보여요'
        got = [m for m in rec['measured'].values() if m['ok']] if rec else []
        if got and not any(math.isfinite(m['contact_z_mm']) for m in got):
            # 검사 노드에 board_z_mm(판 높이)가 없으면 contact_z_mm(두께)를 NaN으로 보냅니다
            return ('두께 값이 오지 않아요 (검사 노드의 board_z_mm 미설정)\n'
                    '강성 히트맵은 볼 수 있어요')
        return '측정값이 모이면 히트맵이 나와요'

    def _refresh_canvas(self):
        rec = self.records.get(self.view_item)
        self.canvas.rec = rec
        self.canvas.live = self.view_item == self.live_item
        lv = self._live_now()                     # 누르는 중이면 그 위치 (CHECK9 고리 등)
        self.canvas.current = ((lv['x_mm'], lv['y_mm']) if lv is not None
                               and lv['item_id'] == self.view_item else self.current_pos)
        self.canvas.now_idx = self._pressing(rec)
        self.canvas.now_check9 = self._pressing_check9(rec)
        if self.view == 1:
            self.canvas.placeholder = self._heat_placeholder(rec)
            if self.dim:
                values = self._heat_values(rec)
                if self.heat3d is not None:
                    self.heat3d.set_data(values, self.kind, self.canvas.selected,
                                         rec['extras'] if rec else (), self.canvas.placeholder)
                else:
                    self.canvas.heat = None if values is None else (values, self.kind)
            else:
                self.canvas.image = self._heat_image(rec)
        self.canvas.update()

    def _heat_image(self, rec):
        """최종 그림이 있으면 그것을, 없으면 지금까지 받은 값으로 그립니다 (NaN은 건너뜀)."""
        if rec is None:
            return None
        values = self._heat_values(rec)
        if values is None:
            return None
        key = (rec['item'], self.kind, tuple(v if math.isfinite(v) else None for v in values))
        if self.heat_cache is None or self.heat_cache[0] != key:
            self.heat_cache = (key, render_heatmap(values, self.kind))   # 한 장만 들고 있음
        return self.heat_cache[1]

    def _heat_values(self, rec):
        """히트맵에 쓸 27점 값: 판정이 오면 전체 지도, 아니면 지금까지 받은 값 (모두 NaN이면 None)."""
        if rec is None:
            return None
        r = rec['result']
        if r:
            values = r['stiffness_map'] if self.kind == STIFFNESS else r['thickness_map']
        elif self.kind == STIFFNESS:                       # 판정 전: 받은 값, 없으면 화면 어림
            values = [math.nan if v is None else v
                      for v in (self._stiff(rec, i) for i in range(len(POINTS)))]
        else:
            values = [rec['measured'][i]['contact_z_mm'] if i in rec['measured'] else math.nan
                      for i in range(len(POINTS))]
        return list(values) if any(math.isfinite(v) for v in values) else None

    def _refresh_side(self):
        rows = []
        rec = self.records.get(self.view_item)
        i = self.canvas.selected
        if rec:
            now = self.view_item == self.live_item and not rec['done']
            rows.append(f'<p style="color:{MUTED};font-size:15px">시트 #{rec["item"]}'
                        f'{" (지금 작업 중)" if now else ""}</p>')
        extra = self.canvas.find_extra(i)
        if isinstance(i, str) and extra is None:
            i = None                                   # 다른 시트를 보거나 측정을 다시 시작함
        if i is None:
            rows.append(f'<p style="color:{MUTED}">시트의 점을 누르면 상세가 여기에 나와요</p>')
        elif extra is not None:
            rows.append(f'<p style="font-size:18px"><b>선택한 점 {extra["label"]}</b></p>')
            k = extra['label'].split('-')[-1]
            items = [('종류', f"3×3 확인 · {extra['zone']}번 점 둘레 {k}번째"),
                     ('좌표', f"({extra['x_mm']:g}, {extra['y_mm']:g}) mm")]
            if extra['ok']:
                items += [('힘', f"{extra['force_n']:.1f} N"),
                          ('깊이', f"{extra['depth_mm']:.1f} mm"),
                          ('두께', thick_text(extra['contact_z_mm'], ' mm'))]
                pct = extra.get('stiffness_pct', math.nan)
                items.append(('강성', f'{pct:+.0f}%' if math.isfinite(pct) else '-'))
            else:
                items.append(('측정', f'<span style="color:{VIOLET}">실패 (접촉 없음 또는 힘 상한 초과)</span>'))
            rows.append(self._table(items))
            why = extra_reasons(rec, extra)
            if why:
                rows.append(reason_html(why))           # 기호가 이 점에 그려지는 이유
        else:
            x, y = POINTS_ROBOT[i]
            edge = POINTS[i][2]
            m = rec['measured'].get(i) if rec else None
            rows.append(f'<p style="font-size:18px"><b>선택한 점 {i + 1}번</b></p>')
            items = [('좌표', f'({x:g}, {y:g}) mm'), ('위치', '가장자리' if edge else '안쪽')]
            if m and m['ok']:
                items += [('힘', f"{m['force_n']:.1f} N"), ('깊이', f"{m['depth_mm']:.1f} mm"),
                          ('두께', thick_text(m['contact_z_mm'], ' mm'))]
            elif m:
                items.append(('측정', f'<span style="color:{VIOLET}">실패 (접촉 없음 또는 힘 상한 초과)</span>'))
            elif (lv := self._live_now()) is not None and lv['kind'] == PRESS27 \
                    and lv['point_idx'] == i + 1 and lv['item_id'] == self.view_item:
                items += self._live_items(lv)[2:]          # 측정 중: 힘 · 깊이 실시간
            else:
                items.append(('측정', '아직 안 함'))
            v = self._stiff(rec, i)
            if v is not None:
                flagged = flagged_points(rec['result'], rec['extras']) if rec else set()
                color = RED if i in flagged else TEXT
                guess = (f' <span style="color:{MUTED}">(어림)</span>'
                         if self._estimated(rec, i) else '')
                items.append(('강성', f'<span style="color:{color}">{v:+.0f}%</span>{guess}'))
            rows.append(self._table(items))
            why = point_reasons(rec, i, v)
            if why:
                rows.append(reason_html(why))           # 왜 재작업 · 불합격 대상인지
        lv = self._live_now()
        if lv is not None and self.view_item == lv['item_id']:
            rows.append(f'<p style="font-size:18px;margin-top:12px"><b>측정 중인 점</b> '
                        f'<span style="color:{P_NOW_LINE}">●</span> '
                        f'<span style="color:{MUTED};font-size:14px">실시간</span></p>')
            rows.append(self._table(self._live_items(lv)))
        m = self.current_msg
        if self.current_pos is not None and m and self.view_item == self.live_item:
            kind = {PRESS27: f"27점 누름 · {m['point_idx']}번",
                    CHECK9: f"3×3 확인 · {m.get('label', '')}"}.get(m['kind'], '기타')
            rows.append(f'<p style="font-size:18px;margin-top:12px"><b>방금 잰 점</b> '
                        f'<span style="color:{P_DONE}">●</span></p>')
            depth = (f"{m['depth_mm']:.1f} mm" if m['ok']
                     else f'<span style="color:{VIOLET}">측정 실패</span>')
            rows.append(self._table([('종류', kind), ('좌표', f"({m['x_mm']:.0f}, {m['y_mm']:.0f})"),
                                     ('힘', f"{m['force_n']:.1f} N"), ('깊이', depth)]))
        rows.append(f'<p style="color:{MUTED};font-size:15px;margin-top:14px">'
                    f'<span style="color:{P_OK}">●</span> 정상 &nbsp;'
                    f'<span style="color:{P_REWORK}">●</span> 재작업 대상 &nbsp;'
                    f'<span style="color:{P_FAIL}">●</span> 불합격 대상<br>'
                    f'<span style="color:{P_NOW}">●</span> 측정 중 &nbsp;'
                    f'<span style="color:{P_DONE}">●</span> 측정 완료 &nbsp;'
                    f'<span style="color:{P_TODO}">●</span> 미측정 &nbsp;'
                    f'<span style="color:{P_MISS}">●</span> 측정 실패<br>'
                    '주황 + = 3×3 확인 점 (11-1 = 11번 점 둘레 첫째, 누르면 값)<br>'
                    '보라 기호 = 펜으로 그릴 표시 · '
                    '강성 + = 단단함, - = 무름</p>')
        self._fit_side(''.join(rows))
        self._refresh_plots()

    SIDE_SCALES = (1.0, 0.94, 0.88, 0.82, 0.76, 0.70, 0.64)
    SIDE_FONT = re.compile(r'font-size:(\d+)px')

    def _side_html(self, html, scale):
        """글자 크기(px)를 모두 scale배 (기본 16px 포함)."""
        body = self.SIDE_FONT.sub(lambda m: f'font-size:{max(10, round(int(m[1]) * scale))}px',
                                  html)
        return f'<div style="font-size:{round(16 * scale)}px">{body}</div>'

    def _fits(self, html, scale, room=1.0):
        self.side_text.setText(self._side_html(html, scale))
        view = self.side_scroll.viewport()
        return self.side_text.heightForWidth(view.width()) <= view.height() * room

    def _fit_side(self, html, force=False, again=False):
        """
        점 상세 글을 스크롤 없이 들어가는 가장 큰 글자로 씁니다.

        실시간 값은 초당 25번 바뀌므로 지금 배율부터 봅니다. 줄이는 건 바로, 키우는 건 한 단계 큰
        글자가 3 % 여유를 두고 SIDE_GROW_S 넘게 들어갈 때만 (점 사이에 실시간 칸이 잠깐 빠져도
        글자가 오락가락하지 않게). 창 크기가 바뀌면 처음부터 다시 맞춥니다.
        """
        if html == self.side_html and not (force or again):
            return
        self.side_html = html
        scales = self.SIDE_SCALES
        k = scales.index(self.side_scale)
        if force:
            k = 0                                   # 창 크기가 바뀌면 처음부터
        elif k > 0 and self._fits(html, scales[k - 1], room=0.97):   # 키울 때는 여유를 둠
            now = time.monotonic()
            if self.side_grow_t is None:
                self.side_grow_t = now
            if now - self.side_grow_t >= SIDE_GROW_S:      # 들어가는 가장 큰 글자로 한 번에
                j = next(j for j in range(k) if j == k - 1 or self._fits(html, scales[j], 0.97))
                self.side_scale, self.side_grow_t = scales[j], None
                self.side_text.setText(self._side_html(html, scales[j]))
                return
        else:
            self.side_grow_t = None
        while k < len(scales) - 1 and not self._fits(html, scales[k]):
            k += 1
        self.side_scale = scales[k]
        self.side_text.setText(self._side_html(html, scales[k]))

    def _refresh_alarms(self):
        unresolved = sum(1 for a in self.alarms if not a['resolved'])
        tab = self.tab_buttons[1]
        tab.setText(f'알람 이력 · 미해결 {unresolved}' if unresolved else f'알람 이력 ({len(self.alarms)})')
        tab.setStyleSheet('' if not unresolved else
                          f'QPushButton{{color:{RED};background:{RED_SOFT};'
                          f'border:1px solid {RED};}}'
                          f'QPushButton:checked{{color:white;background:{RED};'
                          f'border-color:{RED};}}')
        if not self.alarms:
            self.alarm_list.setText(f'<p style="color:{MUTED}">이번 작업에서 발생한 알람이 없어요</p>')
            return
        rows = []
        for a in reversed(self.alarms):
            color = LEVEL_TEXT_COLOR[a['level']]
            t = time.strftime('%H:%M:%S', time.localtime(a['stamp']))
            sheet = f" · 시트 #{a['item_id']}" if a['item_id'] else ''
            state = (f'<span style="color:{RED}"> · 미해결</span>' if not a['resolved'] else
                     (f'<span style="color:{MUTED}"> · 해제됨</span>' if a['level'] == ERR else ''))
            rows.append(f'<p style="margin:0 0 10px 0"><span style="color:{MUTED}">{t}</span> '
                        f'<b style="color:{color}">{LEVEL_NAME[a["level"]]} {a["code"]}</b>'
                        f'<span style="color:{MUTED}">{sheet}</span>{state}<br>'
                        f'<span style="color:{TEXT}">{a["message"]}</span></p>')
        self.alarm_list.setText(''.join(rows))

    def _refresh_points(self):
        rec = self.records.get(self.view_item)
        self.points_title.setText(f'점 측정 · 시트 #{rec["item"]}' if rec else '점 측정')
        flagged = flagged_points(rec['result'], rec['extras']) if rec else set()
        extras = rec['extras'] if rec else []
        self.table.setRowCount(len(POINTS) + len(extras))
        for i, ((x, y), (_sx, _sy, edge)) in enumerate(zip(POINTS_ROBOT, POINTS)):
            m = rec['measured'].get(i) if rec else None
            values = [str(i + 1), f'({x:g}, {y:g})', '가장자리' if edge else '안쪽']
            if m and m['ok']:
                values += [f"{m['force_n']:.1f}", f"{m['depth_mm']:.1f}",
                           thick_text(m['contact_z_mm'])]
            elif m:
                values += [f"{m['force_n']:.1f}", '실패', '실패']
            else:
                values += ['-', '-', '-']
            v = self._stiff(rec, i)
            star = '*' if self._estimated(rec, i) else ''
            values.append('-' if v is None else f'{v:+.0f}{star}')
            for col, text in enumerate(values):
                cell = QTableWidgetItem(text)
                cell.setTextAlignment(Qt.AlignCenter)
                if col == 6 and v is not None and i in flagged:
                    cell.setForeground(QColor(RED))
                elif m and not m['ok'] and col >= 3:
                    cell.setForeground(QColor(VIOLET))
                elif not m and col >= 3:
                    cell.setForeground(QColor(MUTED))
                self.table.setItem(i, col, cell)
        for row, e in enumerate(extras, start=len(POINTS)):     # CHECK9 점 (누른 순서)
            pct = e.get('stiffness_pct', math.nan)
            values = [e['label'], f"({e['x_mm']:g}, {e['y_mm']:g})", f"{e['zone']}번 둘레"]
            values += ([f"{e['force_n']:.1f}", f"{e['depth_mm']:.1f}",
                        thick_text(e['contact_z_mm']),
                        f'{pct:+.0f}' if math.isfinite(pct) else '-'] if e['ok'] else
                       [f"{e['force_n']:.1f}", '실패', '실패', '-'])
            for col, text in enumerate(values):
                cell = QTableWidgetItem(text)
                cell.setTextAlignment(Qt.AlignCenter)
                cell.setForeground(QColor(VIOLET if not e['ok'] and col >= 3 else '#9A3412'))
                self.table.setItem(row, col, cell)
        if rec:
            n = sum(1 for e in rec['extras'] if e['kind'] == CHECK9)
            done = len(rec['measured'])
            guess = any(self._estimated(rec, i) for i in rec['measured'])
            self.points_note.setText(f'27점 중 {done}점 측정 · 추가 측정: 3×3 확인 {n}점 · '
                                     '좌표는 로봇 베이스 mm · 줄을 누르면 시트에서 그 점을 표시해요'
                                     + (' · * = 판정 전 화면 어림값' if guess else ''))
        else:
            self.points_note.setText('작업을 시작하면 측정값이 나와요')

    # ================================================================ 소요시간
    def _track_step(self, s):
        """
        단계별로 작동(RUNNING)한 시간만 더해 잽니다.

        task_manager의 step_times와 같은 방식입니다. 일시정지 · 오류 · 비상정지 시간은 빼고,
        재개로 같은 단계를 다시 지나가면 (멈춘 Action을 다시 보내 1 · 7 · 10단계로 돌아가는 경우)
        그 단계에 더합니다.
        """
        now = time.time()
        running = s['state'] == RUNNING
        key = (s['item_id'], s['step']) if s['item_id'] and s['step'] else None
        cur = self.cur_step
        if cur and cur[2] is not None and (cur[:2] != key or not running):
            rec = self.records.get(cur[0])
            if rec is not None:
                times = rec['step_times']
                times[cur[1]] = times.get(cur[1], 0.0) + max(0.0, now - cur[2])
            cur = (cur[0], cur[1], None)
        if key is None:
            self.cur_step = None
            return
        if cur is None or cur[:2] != key:
            cur = (key[0], key[1], None)
        if running and cur[2] is None:
            cur = (key[0], key[1], now)
        self.cur_step = cur

    @staticmethod
    def _times(rec):
        """로봇이 보낸 값(step_times)을 먼저 쓰고, 없으면 HMI가 잰 값을 씁니다."""
        if not rec:
            return {}
        return {**rec['step_times'], **rec['robot_times']}

    @staticmethod
    def _target(steps):
        if steps & {7, 8, 9}:
            return TARGET_DEFECT, '결함 확정'
        if steps & {5, 6}:
            return TARGET_CHECKED, '확인 거친 정상'
        return TARGET_NORMAL, '정상'

    def _live_elapsed(self):
        """지금 단계에서 이번에 작동 중인 구간의 초 (멈춰 있으면 0)."""
        start = self.cur_step[2]
        return max(0.0, time.time() - start) if start is not None else 0.0

    def _refresh_times(self):
        if not self.times.isVisible():
            return
        rec = self.records.get(self.view_item)
        self.times_title.setText(f'단계별 소요시간 · 시트 #{rec["item"]}' if rec else '단계별 소요시간')
        times = self._times(rec)
        live_step = live_val = None
        if rec and not rec['done'] and self.cur_step and self.cur_step[0] == rec['item']:
            live_step = self.cur_step[1]
            live_val = times.pop(live_step, 0.0) + self._live_elapsed()   # 앞서 작동한 시간 + 지금
        vmax = max(max(times.values(), default=0.0), (live_val or 0.0) * 1.25, 1.0)
        longest = max(times, key=times.get) if rec and rec['done'] and times else None
        for k, (name, bar, value) in enumerate(self.time_rows, start=1):
            name_color, value_color = TEXT, TEXT
            if k in times:
                v = times[k]
                hot = k == longest
                bar.set_frac(v / vmax, AMBER if hot else BLUE)
                value.setText(f'{v:.1f}s')
                if hot:
                    name_color = value_color = AMBER
            elif k == live_step:
                bar.set_frac(live_val / vmax, BLUE, faint=True)
                value.setText(f'{live_val:.1f}s')
                name_color = value_color = BLUE_TEXT
            elif rec and (rec['done'] or (live_step and k < live_step)):
                bar.set_frac(0)
                value.setText('건너뜀')
                name_color = value_color = MUTED
            else:
                bar.set_frac(0)
                value.setText('대기' if rec else '-')
                value_color = MUTED
            name.setStyleSheet(f'color:{name_color};font-size:15px;')
            value.setStyleSheet(f'color:{value_color};font-size:15px;')

        if not rec:
            self.times_total.setText(f'<span style="color:{MUTED}">작업을 시작하면 소요시간이 나와요</span>')
        elif rec['done']:
            total = sum(times.values())
            target, kind = self._target(set(times))
            ok = total <= target
            self.times_total.setText(
                f'합계 <b style="font-size:18px">{total:.1f}초</b> &nbsp; '
                f'<span style="color:{GREEN if ok else RED}">목표 {target}초 '
                f'{"이내" if ok else "초과"}</span> <span style="color:{MUTED}">({kind} 기준)</span>')
        else:
            so_far = sum(times.values()) + (live_val or 0)
            self.times_total.setText(
                f'지금까지 <b style="font-size:18px">{so_far:.1f}초</b> &nbsp; '
                f'<span style="color:{MUTED}">합계와 목표 비교는 시트가 끝나면 나와요</span>')

        totals = [sum(self._times(r).values()) for r in self.records.values()
                  if r['done'] and r['grade'] != MANUAL and self._times(r)]
        if totals:
            avg = sum(totals) / len(totals)
            ok = avg <= TARGET_LINE_AVG
            self.times_avg.setText(
                f'<span style="color:{MUTED}">이번 작업 평균</span> <b>{avg:.1f}초</b> '
                f'<span style="color:{MUTED}">(완료 {len(totals)}장) · '
                f'평균 목표 {TARGET_LINE_AVG}초 이하</span> '
                f'<span style="color:{GREEN if ok else RED}">{"이내" if ok else "초과"}</span>')
        else:
            self.times_avg.setText(f'<span style="color:{MUTED}">이번 작업 평균: 아직 끝난 시트가 없어요</span>')

    @staticmethod
    def _estimated(rec, i):
        """판정 전이고 강성 %를 화면이 어림한 점인지 (점 메시지의 stiffness_pct가 NaN일 때)."""
        if not rec or rec['result']:
            return False
        m = rec['measured'].get(i)
        return bool(m and not math.isfinite(m['stiffness_pct'])
                    and i in MainPage._estimates(rec))

    @staticmethod
    def _estimates(rec):
        """지금까지 받은 PRESS27 깊이로 어림한 강성 % (점 번호 → %). 받은 점이 바뀔 때만 다시 계산."""
        depths = {i: m['depth_mm'] for i, m in rec['measured'].items() if m['ok']}
        key = tuple(sorted(depths.items()))
        if rec.get('stiff_est', (None,))[0] != key:
            rec['stiff_est'] = (key, estimate_stiffness(depths))
        return rec['stiff_est'][1]

    @staticmethod
    def _stiff(rec, i):
        """i번 점의 강성 %. 판정이 왔으면 stiffness_map, 아니면 점 메시지의 값 (NaN이면 None)."""
        if not rec:
            return None
        if rec['result']:
            v = rec['result']['stiffness_map'][i]
            return v if math.isfinite(v) else None
        m = rec['measured'].get(i)
        if not m:
            return None
        if math.isfinite(m['stiffness_pct']):           # 검사 노드가 채운 값
            return m['stiffness_pct']
        return MainPage._estimates(rec).get(i)

    # ================================================================ 로봇 상태
    @staticmethod
    def _joint_values(m):
        """
        관절 메시지 → (각도 rad 6개, 토크 N·m 6개 또는 None). 이름이 맞으면 이름 순서로.

        토크는 NaN인 관절만 None, 모두 0 · NaN이면 전체 None (convert.joint_torques).
        """
        order = joint_order(m.get('name'))
        pos = m.get('position') or []
        q = [pos[i] for i in order] if len(pos) > max(order) else []
        return q, joint_torques(m)

    def _refresh_robot(self):
        if not self.robot_win.isVisible():
            return
        m = self.joint_msg
        if m is None:
            self.robot_age.setText(f'<span style="color:{AMBER}">관절 값을 아직 받지 못했어요 '
                                   '(/dsr01/joint_states)</span>')
        else:
            age = time.monotonic() - self.joint_rx
            if age > JOINT_STALE_S:
                self.robot_age.setText(f'<span style="color:{AMBER}">마지막 값 · {age:.0f}초 전 '
                                       '(수신 끊김)</span>')
            else:
                src = m.get('effort_source')
                source = (' · 토크: 두산 토크 서비스' if src == 'service' else
                          f' · 토크: 마지막 값 {m.get("torque_age_s", 0):.1f}초 전'
                          if src == 'service_old' else '')
                self.robot_age.setText(f'<span style="color:{GREEN}">●</span> 실시간 · '
                                       f'{"움직이는 중" if self.joint_moving else "멈춤"}{source}')
            q, tau = self._joint_values(m)
            for k, (angle, torque, bar) in enumerate(self.robot_rows):
                angle.setText(f'{math.degrees(q[k]):+.1f}°' if q and math.isfinite(q[k]) else '-')
                if tau is None or tau[k] is None:       # 토크 없음 또는 그 관절만 NaN
                    torque.setText('-')
                    bar.set_frac(0)
                    continue
                frac = abs(tau[k]) / TORQUE_REF[k]
                torque.setText(f'{tau[k]:+.1f} N·m')
                old = m.get('effort_source') == 'service_old'     # 흐리게 = 마지막 값
                bar.set_frac(frac, RED if frac >= 0.9 else AMBER if frac >= 0.7 else BLUE,
                             faint=old)
            self.torque_missing.setVisible(tau is None)
            self.torque_missing.setText('토크 값이 오지 않아요 (joint_states의 effort가 비었거나 0 · NaN뿐이고, '
                                        '두산 토크 서비스도 3초 넘게 응답 없음)')

        g = self.grip_msg
        if g is None or not g.get('position') or not math.isfinite(g['position'][0]):
            grip = '<b>-</b> <span style="color:{0}">(값 없음)</span>'.format(MUTED)
        else:
            busy = any(abs(e) > 1e-6 for e in g.get('effort') or [])
            stale = time.monotonic() - self.grip_rx > JOINT_STALE_S
            state = '마지막 값' if stale else ('움직이는 중' if busy else '멈춤')
            grip = (f'<b>{grip_width_mm(g["position"][0]):.0f} mm</b> '
                    f'<span style="color:{MUTED}">· {state}</span>')
        self.robot_extra.setText(
            f'<span style="color:{MUTED}">그리퍼 폭</span> {grip}')

    @staticmethod
    def _table(items):
        cells = ''.join(f'<tr><td style="color:{MUTED};padding:3px 14px 3px 0">{k}</td>'
                        f'<td style="padding:3px 0"><b>{v}</b></td></tr>' for k, v in items)
        return f'<table style="font-size:16px">{cells}</table>'
