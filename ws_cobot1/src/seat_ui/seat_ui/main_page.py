"""
검사 화면: 상단 바, 시트별 보기 (121칸 누름 시트 · 히트맵 · 판정), 오른쪽 탭, 로그 서랍, 팝업 창, 하단 버튼.

오른쪽 탭: 현재 점 (지금 누르는 점, 실시간) · 점 상세 (고른 칸) · 수동 조작 (관절 · 그리퍼) · 알람 이력.
"""

from functools import partial
import importlib.util
import math
import re
import time

from PyQt5.QtCore import pyqtSignal, QElapsedTimer, QRegularExpression, Qt, QTimer
from PyQt5.QtGui import QColor, QRegularExpressionValidator
from PyQt5.QtWidgets import (
    QAbstractItemView, QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel,
    QLineEdit,
    QMessageBox, QPlainTextEdit, QPushButton, QScrollArea, QSizePolicy,
    QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from .constants import (
    AMBER, BAR_ERR, BAR_MUTED, BAR_TEXT, BLUE, BLUE_DIM, BLUE_TEXT, CHECK9, DEFECT_TEXT,
    dense_cell, DENSE_GRID, DENSE_ORDER, ERR, ERROR, ESTOP, FAIL, GRADE_COLOR, GRADE_TEXT, GREEN,
    GRIP_CLOSE_MM, GRIP_OPEN_MM, grip_width_mm, HOME_JOINTS_DEG, HOME_TOL_DEG, INFO, is_edge,
    JOINT_LIMITS_DEG, JOINT_STALE_S, JOINTS, LAMP_COLOR, LEVEL_NAME, LINE, LINK_TIMEOUT, LOG_LINES,
    MANUAL, MANUAL_BIG_DEG, MANUAL_SPEEDS, MANUAL_STEP_DEG, MUTED, P_DONE, P_FAIL, P_MISS, P_NOW,
    P_NOW_LINE, P_OK, P_REWORK, P_TODO, PANEL, PANEL2, PASS, PAUSED, PRESS27, READY, RED, RED_SOFT,
    reseat_after, REWORK, RUNNING, SHOWN_STEPS, STAGES, STATE_COLOR_BAR, STATE_TEXT, step_no,
    STEP_TEXT,
    step_text, STIFFNESS, TARGET_CHECKED, TARGET_DEFECT, TARGET_LINE_AVG, TARGET_NORMAL, TEXT,
    THICKNESS, to_robot, TORQUE_REF, VIOLET, WARN,
)
from .convert import joint_order, joint_torques, speed_text
from .drawing import render_heatmap, signed, thick_text
from .grid import heat_values, MIN_GROUP, stiffness_pct, void_cells
from .guide import guide, notice
from .judge_help import method_parts, point_reasons, reason_html, sheet_html
from .live import DEPTH_MM, FORCE_BAR_N, meter
from .press_chart import (
    aligned_ref, curve_pct, median_curve, pair_rows, PairChart, PressChart, resample,
    sheet_pcts, void_line,
)
from .widgets import (
    ArrowCombo, CELL_AT, dot_icon, GradeTile, JointSlider, label, Lamp, panel, ResultView,
    SheetCanvas,
    StageBar, StepBar,
)

HAS_3D = importlib.util.find_spec('matplotlib') is not None     # 3D 히트맵 (처음 볼 때 불러옴)


def new_record(item):
    """시트 한 장의 화면 기록."""
    return {'item': item, 'slot': 0, 'result': None, 'final': False,
            'done': False, 'grade': None, 'finished': None,
            'step_times': {}, 'robot_times': {},   # 단계 → 초 (HMI 측정 / InspectionResult.step_times)
            'points': {},       # 고밀도 121점: (행, 열) → 점 (MeasurePoint + number 1~121 · cell)
            'other_warned': False}      # 27점 방식 점을 받아 한 번 알렸는지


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
    ('현재 점 · 점 상세',
     '현재 점은 지금 누르는 점(측정 4단계)의 최대 힘 · 누른 깊이를 실시간으로 보여 줘요. '
     '점 상세는 시트에서 누른 칸을 보여 줘요. 칸을 누르면 점 상세로 바뀌어요.'),
    ('수동 조작',
     '작동 중이 아닐 때(대기 · 일시정지 · 오류 · 비상정지) 써요. 수동 조작 켜기를 누른 뒤 슬라이더를 끌어 '
     f'놓거나 − / +를 누르면 그 관절 · 그리퍼가 움직여요. {MANUAL_BIG_DEG:.0f}°보다 크게 움직이면 한 번 더 '
     '물어요. 켜 둔 동안은 작업 시작 · 재개 · 리셋이 막히고, 다른 탭으로 가면 꺼져요. 홈 위치로는 z 220mm보다 '
     '낮으면 220mm로 수직 상승한 뒤 홈으로 가고 RG2를 열어요. 일시정지 중에 수동으로 움직였으면 홈 위치로를 누른 뒤 재개할 수 있어요.'),
]
TAB_NOW, TAB_DETAIL, TAB_MANUAL, TAB_ALARM = range(4)
TAB_PAGE = (0, 0, 1, 2)     # 탭 → side_stack 쪽 (현재 점과 점 상세는 같은 글 자리를 씀)
MANUAL_STATES = (READY, PAUSED, ERROR, ESTOP)     # 수동 조작을 쓸 수 있는 셀 상태 (작동 중만 안 됨)
GRIP_STEP_MM = 5.0          # 그리퍼 − / + 한 번
NOTICE_S = 60.0             # 작동 중 경고 안내를 띄워 두는 시간 (대기 중에는 시작 전까지)
MANUAL_SETTLE_S = 0.6       # 관절 이동을 보낸 뒤 이만큼은 '움직이는 중'으로 봄 (joint_states가 늦게 따라옴)
MOTION_STALE_S = 2.0    # 속도가 이만큼 안 오면 '-'
LIVE_STALE_S = 1.0      # 실시간 최대 힘 · 깊이가 이만큼 안 오면 '기다리는 중'
SIDE_GROW_S = 1.0       # 점 상세 글자를 다시 키우기 전에 기다리는 시간
GRADE_CODE_WEB = {PASS: 'pass', REWORK: 'rework', FAIL: 'fail', MANUAL: 'manual'}   # 웹 등급 색
LIVE_CODE = {READY: 'ready', RUNNING: 'running', PAUSED: 'paused', ERROR: 'error', ESTOP: 'estop'}
PEN_DOWN_S = 0.15       # 웹 잉크: 마킹 힘이 이 시간 안에 0.3 N 넘었으면 펜이 닿음 (관절 10 Hz)
WEB_EVERY = 1           # 웹 값은 화면 갱신(0.25초)마다 (웹 화면도 0.25초마다 읽음: 누르는 동작이 보이게)
SCROLL_BG = f'QScrollArea, QScrollArea > QWidget > QWidget {{background:{PANEL};}}'
LEVEL_TEXT_COLOR = {INFO: '#1D4ED8', WARN: '#B45309', ERR: '#B91C1C'}
POINT_COLUMNS = ['번호', '행-열', '좌표 (mm)', '위치', '힘 (N)', '깊이 (mm)', '두께 (mm)', '강성 (%)']


def slot_choices(n):
    """투입대 칸 고르기: 전체부터, 그다음 칸이 많은 것부터 (n=2: [1,2], [1], [2])."""
    from itertools import combinations
    out = []
    for k in range(n, 0, -1):
        out += [list(c) for c in combinations(range(1, n + 1), k)]
    return out


def slot_name(slots, n):
    names = '·'.join(str(k) for k in slots)
    if len(slots) == n:
        return f'전체 ({names}번 칸)'
    return f'{names}번 칸만'


class MainPage(QWidget):

    logout = pyqtSignal()

    def __init__(self, backend, db, web_state=None):
        super().__init__()
        self.backend, self.db = backend, db
        self.web_state = web_state            # 작업자용 웹 화면에 내보낼 값 (없으면 안 내보냄)
        params = getattr(backend, 'params', None) or {}
        self.slot_count = max(1, int(params.get('slot_count', getattr(backend, 'SLOTS', 2))))
        self.max_slots = self.slot_count      # 12-18: 작업 시작 옆에서 1~max_slots장 고름
        self.user = 'admin'
        self.cell = backend.snapshot()
        self.prev_counts = self._counts(self.cell)
        self.records = {}                     # item_id → 시트 기록 (이번 작업)
        self.live_item, self.view_item, self.follow = 0, 0, True
        self.run_open = False
        self.run_started = False          # 새 작업을 연 뒤 RUNNING을 한 번이라도 받았는지
        self.alarms, self.logs, self.log_level = [], [], None
        self.current_pos, self.current_msg = None, None     # 방금 잰 점 (로봇 좌표 · 점)
        self.live = None                      # 지금 누르는 점의 실시간 값 (RT 토픽, live.py)
        self.side_tab = TAB_DETAIL            # 오른쪽 탭 (TAB_*)
        self.manual_armed = False             # 수동 조작 켬 (켜 둔 동안 작업 시작 · 리셋 막힘)
        self.manual_speed = 0                 # MANUAL_SPEEDS 번호 (처음은 느리게)
        self.manual_target = [None] * 6       # 보낸 목표 각도 (°), 도착하면 None
        self.manual_sent_t = -math.inf        # 마지막 관절 이동을 보낸 시각
        self.manual_moved = False             # 켠 뒤 관절 이동을 보냈는지 (끌 때 정지를 보냄)
        self.armed_state = None               # 켤 때의 셀 상태 (바뀌면 끔)
        self.manual_calling = False           # 수동 명령 응답을 기다리는 중 (그동안 다른 명령은 안 보냄)
        self.manual_dirty = False             # 대기가 아닐 때 수동으로 움직였음 → 홈에 와야 재개 (대기 · 작동에서 풂)
        self.home_was_busy = False            # 홈 위치로가 가는 중이었음 (끝나면 알림)
        self.grip_target = None               # 보낸 그리퍼 목표 폭 (mm), 도착하면 None
        self.joint_msg, self.joint_rx, self.joint_moving = None, 0.0, False
        self.grip_msg, self.grip_rx = None, 0.0
        self.view, self.kind = 0, STIFFNESS
        self.dim = 0                          # 히트맵 0 = 2D, 1 = 3D
        self.heat3d = None                    # 3D 히트맵 (matplotlib, 처음 3D를 누를 때 만듦)
        self.has_3d = HAS_3D
        self.accum_ms = 0
        self.ticks = 0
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

        backend.state.connect(self.on_state)
        backend.point.connect(self.on_point)
        backend.judged.connect(self.on_judged)
        backend.result.connect(self.on_result)
        backend.joints.connect(self.on_joints)
        backend.gripper.connect(self.on_gripper)
        if hasattr(backend, 'motion'):
            backend.motion.connect(self.on_motion)
        if hasattr(backend, 'probe'):
            backend.probe.connect(self.on_probe)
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

        # 12-18: 예전 진행 글 줄 자리에 이번 작업 투입대 칸 고르기 (콤보박스).
        # 고른 칸만 번호 순서대로 (전체 / 1번만 / 2번만 ...). 대기 상태에서만 바뀌고,
        # 작업 시작 때 task_manager run_slots로 보냅니다. 진행 글은 위 단계 막대에 있음.
        strip = panel()
        s = QHBoxLayout(strip)
        s.setContentsMargins(14, 8, 14, 8)
        s.setSpacing(12)
        s.addWidget(label('이번 작업 투입대', 16, MUTED))
        self.slots_box = ArrowCombo()
        self.slot_choices = slot_choices(self.max_slots)
        for slots in self.slot_choices:
            self.slots_box.addItem(slot_name(slots, self.max_slots))
        self.slots_box.setMinimumWidth(240)
        self.slots_box.setToolTip('이번 작업에 투입대에서 가져올 칸 (대기 상태에서만 바뀜)')
        self.slots_box.currentIndexChanged.connect(self._slots_changed)
        s.addWidget(self.slots_box)
        self.slots_label = label('', 16, TEXT, True)
        s.addWidget(self.slots_label)
        self.item_text = label('', 16, MUTED)       # (예전 진행 글: 이제 안 보임)
        self.item_text.hide()
        self.detail_text = label('', 17, TEXT, True)
        self.detail_text.setWordWrap(True)          # 연결이 끊겼을 때만 경고를 띄움
        s.addWidget(self.detail_text, 1)
        self._slots_changed()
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
        for b in self.dim_buttons:              # 히트맵일 때만 보임 (matplotlib가 없으면 3D 없음)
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
        # 현재 점 · 점 상세는 따로 고릅니다 (같은 글 자리를 쓰지만 보여 주는 점이 다름)
        self.tab_group, self.tab_buttons = self._segmented(
            ['● 현재 점', '점 상세', '수동 조작', '알람 이력'], self._set_tab, checked=TAB_DETAIL)
        tips = ('지금 누르는 점의 최대 힘 · 누른 깊이를 실시간으로 봐요 (측정 4단계)',
                '시트에서 누른 칸의 측정값을 봐요', '관절 · 그리퍼 슬라이더 (작동 중이 아닐 때)', '')
        for b, tip in zip(self.tab_buttons, tips):
            b.setToolTip(tip)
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
        detail_page = QWidget()                 # 점 상세: 왼쪽 글, 오른쪽 그래프 자리
        detail_page.setObjectName('detail')     # 글과 그래프 자리 사이 틈도 패널 색으로
        detail_page.setAttribute(Qt.WA_StyledBackground, True)
        detail_page.setStyleSheet(f'QWidget#detail {{background:{PANEL};}}')
        dl = QHBoxLayout(detail_page)
        dl.setContentsMargins(0, 0, 0, 0)
        dl.setSpacing(10)
        dl.addWidget(side_scroll, 4)
        # 12-18: 판정(곡선 기준)과 맞춘 그래프 2개 (press_chart.py): 위 = 기준 비교
        # (현재 점 탭은 실시간), 아래 = 이웃과 짝 평균 vs 20 % 기공 선
        colors = {'panel': PANEL, 'line': PANEL2, 'text': TEXT, 'muted': MUTED, 'cur': BLUE,
                  'ref': '#8A97AD', 'void': RED, 'band': '#EEF4FD', 'soft': '#FCA5A5',
                  'stiff': '#BBF7D0', 'ok': GREEN}
        self.chart, self.pair_chart = PressChart(colors), PairChart(colors)
        self.graph_slot = QWidget()
        gl = QVBoxLayout(self.graph_slot)
        gl.setContentsMargins(0, 0, 0, 0)
        gl.setSpacing(6)
        gl.addWidget(self.chart, 3)
        gl.addWidget(self.pair_chart, 2)
        dl.addWidget(self.graph_slot, 5)
        self.side_stack.addWidget(detail_page)
        self.side_stack.addWidget(self._manual_page())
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

    def _manual_page(self):
        """
        수동 조작 탭: 켜기 · 속도 · 정지, 관절 J1~J6 슬라이더, 그리퍼 열기 / 닫기.

        슬라이더는 지금 관절 각도를 따라가고, 손잡이를 끌어 놓으면 그 각도로 움직입니다 (_move_joint).
        """
        page = QWidget()
        page.setObjectName('manual')
        page.setAttribute(Qt.WA_StyledBackground, True)
        page.setStyleSheet(f'QWidget#manual {{background:{PANEL};}}')
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 4, 8, 4)
        lay.setSpacing(10)
        self.manual_status = QLabel()
        self.manual_status.setWordWrap(True)
        self.manual_status.setTextFormat(Qt.RichText)
        lay.addWidget(self.manual_status)

        top = QHBoxLayout()
        top.setSpacing(8)
        self.arm_btn = QPushButton('수동 조작 켜기')
        self.arm_btn.setObjectName('arm')
        self.arm_btn.setCheckable(True)
        self.arm_btn.setMinimumHeight(44)
        self.arm_btn.clicked[bool].connect(self._arm)
        top.addWidget(self.arm_btn)
        top.addSpacing(6)
        top.addWidget(label('속도', 15, MUTED))
        self.mspeed_group, self.mspeed_buttons = self._segmented(
            [f'{name} {v:.0f}°/s' for name, v in MANUAL_SPEEDS], self._set_manual_speed)
        for b in self.mspeed_buttons:
            b.setObjectName('chip')
            top.addWidget(b)
        top.addStretch(1)
        self.mhome_btn = QPushButton('⌂ 홈 위치로')
        self.mhome_btn.setObjectName('mhome')
        self.mhome_btn.setMinimumHeight(44)
        self.mhome_btn.setToolTip('(낮으면) z 220mm로 수직 상승 → 홈 관절 → /motion/home으로 홈 확인 · '
                                  'RG2 열기. 무언가 쥐고 있으면 열지 않아요. 정지를 누르면 멈춰요')
        self.mhome_btn.clicked.connect(self._manual_home)
        top.addWidget(self.mhome_btn)
        self.mstop_btn = QPushButton('■ 정지')
        self.mstop_btn.setObjectName('mstop')
        self.mstop_btn.setMinimumHeight(44)
        self.mstop_btn.setToolTip('수동으로 보낸 관절 이동을 부드럽게 멈춰요 (두산 move_stop). '
                                  '위험할 때는 비상정지를 누르세요')
        self.mstop_btn.clicked.connect(self._manual_stop)
        top.addWidget(self.mstop_btn)
        lay.addLayout(top)

        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(6)
        self.joint_ctrls, self.joint_entries = [], []
        for k, name in enumerate(JOINTS):
            lo, hi = JOINT_LIMITS_DEG[k]
            minus, plus = QPushButton('−'), QPushButton('+')
            for b, d in ((minus, -MANUAL_STEP_DEG), (plus, MANUAL_STEP_DEG)):
                b.setObjectName('small')
                b.setFixedSize(44, 36)
                b.setToolTip(f'{name} {d:+.0f}°')
                b.clicked.connect(partial(self._nudge, k, d))
            slider = JointSlider(lo, hi)
            slider.setToolTip(f'{name}: {lo:+.0f}° ~ {hi:+.0f}° · 끌어 놓으면 그 각도로 움직여요')
            slider.valueChanged.connect(partial(self._slider_moved, k))
            slider.sliderReleased.connect(partial(self._slider_released, k))
            angle = label('-', 17, TEXT, True)
            angle.setMinimumWidth(76)
            angle.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            target = label('', 14, MUTED)
            target.setMinimumWidth(96)
            entry = self._number_box('°', f'{name} 각도(°)를 넣고 Enter: {lo:+.0f} ~ {hi:+.0f}',
                                     partial(self._joint_typed, k))
            row = (label(name, 16, TEXT, True), minus, slider, plus, entry, angle, target)
            for col, w in enumerate(row):
                grid.addWidget(w, k, col)
            self.joint_ctrls.append((minus, slider, plus, angle, target))
            self.joint_entries.append(entry)
        # 그리퍼: 관절과 같은 줄 모양 (0.1 mm, 0 = 닫힘 ~ 110 mm = 열림)
        gminus, gplus = QPushButton('−'), QPushButton('+')
        for b, d in ((gminus, -GRIP_STEP_MM), (gplus, GRIP_STEP_MM)):
            b.setObjectName('small')
            b.setFixedSize(44, 36)
            b.setToolTip(f'그리퍼 {d:+.0f} mm')
            b.clicked.connect(partial(self._grip_nudge, d))
        self.grip_slider = JointSlider(GRIP_CLOSE_MM, GRIP_OPEN_MM)
        self.grip_slider.setToolTip(f'그리퍼 폭 {GRIP_CLOSE_MM:.0f} ~ {GRIP_OPEN_MM:.0f} mm · '
                                    '끌어 놓으면 그 폭으로 움직여요')
        self.grip_slider.valueChanged.connect(self._grip_slider_moved)
        self.grip_slider.sliderReleased.connect(
            lambda: self._grip(self.grip_slider.value() / 10))
        self.grip_width = label('-', 17, TEXT, True)
        self.grip_width.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.grip_goal = label('', 14, MUTED)
        self.grip_entry = self._number_box(
            'mm', f'그리퍼 폭(mm)을 넣고 Enter: {GRIP_CLOSE_MM:.0f} ~ {GRIP_OPEN_MM:.0f}',
            self._grip_typed)
        row = (label('그리퍼', 16, TEXT, True), gminus, self.grip_slider, gplus, self.grip_entry,
               self.grip_width, self.grip_goal)
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f'background:{LINE};')
        grid.addWidget(line, len(JOINTS), 0, 1, len(row))
        for col, w in enumerate(row):
            grid.addWidget(w, len(JOINTS) + 1, col)
        self.grip_ctrls = (gminus, self.grip_slider, gplus)
        grid.setColumnStretch(2, 1)
        lay.addLayout(grid)

        grip = QHBoxLayout()
        grip.setSpacing(8)
        self.mgrip_text = QLabel()
        self.mgrip_text.setTextFormat(Qt.RichText)
        grip.addWidget(self.mgrip_text, 1)
        self.grip_open_btn = QPushButton(f'그리퍼 열기 ({GRIP_OPEN_MM:.0f} mm)')
        self.grip_close_btn = QPushButton(f'그리퍼 닫기 ({GRIP_CLOSE_MM:.0f} mm)')
        for b, w in ((self.grip_open_btn, GRIP_OPEN_MM), (self.grip_close_btn, GRIP_CLOSE_MM)):
            b.setMinimumHeight(44)
            b.clicked.connect(partial(self._grip, w))
            grip.addWidget(b)
        lay.addLayout(grip)
        note = label(f'작동 중이 아닐 때(대기 · 일시정지 · 오류 · 비상정지) 움직여요. 슬라이더 손잡이를 끌어 '
                     f'놓거나 − / + (관절 {MANUAL_STEP_DEG:.0f}°, 그리퍼 {GRIP_STEP_MM:.0f} mm)를 '
                     '누르거나, 옆 칸에 수를 넣고 Enter를 누르면 '
                     f'그것만 움직이고, 관절이 {MANUAL_BIG_DEG:.0f}°보다 크면 한 번 더 물어요. 움직이는 동안에는 '
                     '다음 관절 명령을 받지 않아요. 켜 둔 동안 작업 시작 · 재개 · 리셋은 막히고, 다른 탭으로 '
                     '가면 꺼져요. 일시정지 중에 움직였으면 홈 위치로를 누른 뒤 재개해요 (멈춘 단계부터).',
                     13, MUTED)
        note.setWordWrap(True)
        lay.addWidget(note)
        lay.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(page)
        scroll.setStyleSheet(SCROLL_BG)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        return scroll

    def _number_box(self, unit, tip, on_enter):
        """수동 조작 수치 입력 칸. Enter를 눌러야만 움직입니다 (다른 곳을 눌러 칸을 떠나도 안 보냄)."""
        box = QLineEdit()
        box.setObjectName('num')
        box.setPlaceholderText(unit)
        box.setToolTip(tip)
        box.setFixedWidth(92)
        box.setAlignment(Qt.AlignRight)
        number = QRegularExpression(r'[-+]?\d{0,3}([.,]\d?)?')     # 숫자 · 부호 · 소수 한 자리만
        box.setValidator(QRegularExpressionValidator(number))
        box.returnPressed.connect(on_enter)
        return box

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
        self.notice = None                      # (제목, 글, 시각): 멈추지 않는 경고의 할 일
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
        # 도움말 왼쪽: 로봇 손끝 속도 (글자만, 누르는 곳 아님). 누르는 힘은 점 상세의 현재 점에서 봄
        self.speed_text = QLabel()
        self.speed_text.setTextFormat(Qt.RichText)
        self.speed_text.setToolTip('로봇 손끝(TCP) 이동 속도 · 두산 get_current_velx (base 기준)')
        self.speed_text.setMinimumWidth(150)
        foot.addWidget(self.speed_text)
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
        self.points, lay, self.points_title = self._popup_frame('점 측정', 820)
        self.table = QTableWidget(len(DENSE_GRID), len(POINT_COLUMNS))
        self.table.setHorizontalHeaderLabels(POINT_COLUMNS)
        self.table.verticalHeader().hide()
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setDefaultSectionSize(30)
        self.table.setFixedHeight(30 * 12 + 34)
        self.table.cellClicked.connect(lambda r, _c: self._select(DENSE_GRID[r][:2]))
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
        for row, k in enumerate(SHOWN_STEPS, start=1):
            number = label(str(step_no(k)), 14, MUTED)
            name = label(STEP_TEXT[k], 15, TEXT)
            bar = StepBar()
            value = label('', 15, TEXT)
            value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            value.setMinimumWidth(56)
            for col, w in enumerate((number, name, bar, value)):
                grid.addWidget(w, row - 1, col)
            self.time_rows.append((k, name, bar, value))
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
        self.motion = {}                      # 'speed_mm_s' → (값, 받은 시각)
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
        # 넓게 두고 설명을 두 단(① ② ③ | ④ ⑤)으로 놓아 1920 × 1080에서 스크롤 없이 다 보이게
        self.judge_win, lay, self.judge_title = self._popup_frame('판정 방법', 1480)
        self.judge_sheet = QLabel()
        self.judge_sheet.setWordWrap(True)
        self.judge_sheet.setTextFormat(Qt.RichText)
        self.judge_sheet.setStyleSheet(f'background:#F5F9FF;border:1px solid {LINE};'
                                       'border-radius:8px;padding:8px 12px;')
        lay.addWidget(self.judge_sheet)
        head, left, right = method_parts()

        def text(html):
            w = QLabel(html)
            w.setWordWrap(True)
            w.setTextFormat(Qt.RichText)
            w.setAlignment(Qt.AlignLeft | Qt.AlignTop)
            return w
        lay.addWidget(text(head))
        cols = QHBoxLayout()
        cols.setSpacing(28)
        cols.addWidget(text(left), 1)
        cols.addWidget(text(right), 1)
        lay.addLayout(cols)
        lay.addStretch(1)                       # 남는 높이는 아래로

    def _refresh_judge(self):
        if not self.judge_win.isVisible():
            return
        rec = self.records.get(self.view_item)
        item = f' · 시트 #{self.view_item}' if rec else ''
        self.judge_sheet.setText(f'<b style="font-size:16px;color:{TEXT}">지금 보는 시트{item}</b>'
                                 + sheet_html(rec))
        self._refit(self.judge_win)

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
        lay = frame.layout()
        if lay.hasHeightForWidth():             # 줄바꿈 글: 이 폭에서 실제로 필요한 높이 (잘리지 않게)
            need = lay.totalHeightForWidth(frame.width())
            frame.resize(frame.width(), max(frame.height(), need))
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
        self._toggle(self.points)
        self._refresh_points()
        self._refit(self.points)

    def _toggle_times(self):
        self._toggle(self.times)
        self._refresh_times()
        self._refit(self.times)

    def _toggle_robot(self):
        self._toggle(self.robot_win)
        self._refresh_robot()
        self._refit(self.robot_win)

    def _toggle_judge(self):
        self._toggle(self.judge_win)
        self._refresh_judge()
        self._refit(self.judge_win)

    def _refit(self, frame):
        """열린 팝업의 글이 바뀌어 필요한 높이가 달라졌으면 다시 맞춤 (아래가 잘리지 않게, 스크롤 없이)."""
        if not frame.isVisible():
            return
        lay = frame.layout()
        need = (lay.totalHeightForWidth(frame.width()) if lay.hasHeightForWidth()
                else lay.totalSizeHint().height())
        if need != frame.height():
            self._place(frame)

    def _toggle_log(self):
        show = not self.log_view.isVisible()
        self.log_view.setVisible(show)
        self.log_toggle.setText('▾ 로그' if show else '▸ 로그')
        QTimer.singleShot(0, lambda: [self._place(f) for f in self.popups if f.isVisible()])

    # ================================================================ 버튼
    def _call(self, name, fn, category='명령', fail=ERR):
        ok, message = fn()
        self.feedback.setText(message)
        self.feedback.setStyleSheet(f'color:{BAR_MUTED if ok else BAR_ERR};font-size:14px;')
        self.log(INFO if ok else fail, category, f'{name} → {"성공" if ok else "실패"}: {message}')
        return ok

    def _say(self, text, bad=True):
        """아래 바 안내 글 (명령을 보내지 않고 막았을 때)."""
        self.feedback.setText(text)
        self.feedback.setStyleSheet(f'color:{BAR_ERR if bad else BAR_MUTED};font-size:14px;')

    def _start(self):
        if self.cell['state'] == READY and hasattr(self.backend, 'set_run_slots'):
            picked = self._picked_slots()
            if not picked:
                self._say('투입대 칸을 하나 이상 고르세요')
                return
            # 이어서 하는 시트가 있으면 task_manager가 거절함: 그때는 기존 칸 그대로 시작
            if self._call('투입대 칸', lambda: self.backend.set_run_slots(picked), fail=WARN):
                self.slot_count = len(picked)
        if not self.run_open and self.cell['state'] == READY:
            self._new_run()
        self._call('작업 시작', self.backend.start)

    def _picked_slots(self):
        return list(self.slot_choices[max(0, self.slots_box.currentIndex())])

    def _slots_changed(self, *_):
        self.slots_label.setText(f'· 시트 {len(self._picked_slots())}장')

    def _pause_or_resume(self):
        if self.cell['state'] == PAUSED:
            step, item = self.cell['step'], self.cell['item_id']
            if self.manual_armed or self._manual_away():
                self._say('수동 조작을 끄세요' if self.manual_armed else
                          '수동으로 움직였어요. 수동 조작 탭에서 홈 위치로를 누른 뒤 재개하세요')
                return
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
        if rec['result'] or not rec['points']:
            return
        rec['points'] = {}
        self.db.discard(rec['item'])
        self.current_pos = self.current_msg = None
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
        self._disarm('로그아웃해서 수동 조작을 껐어요')
        self.log(INFO, '접속', f'{self.user} 로그아웃')
        self.logout.emit()

    def on_login(self, user):
        self.user = user
        self.log(INFO, '접속', f'{user} 로그인')

    def _set_view(self, i):
        self.view = i
        self.view_group.button(i).setChecked(True)  # 코드에서 바꿔도 탭 표시가 맞게
        for b in self.kind_buttons:
            b.setVisible(i == 1)
        for b in self.dim_buttons:
            b.setVisible(i == 1 and self.has_3d)
        use3d = i == 1 and self.dim and self._heat3d() is not None
        self.stack.setCurrentIndex(1 if i == 2 else 2 if use3d else 0)
        self.canvas.mode = 'heat' if i == 1 else 'press'
        self._refresh_canvas()

    def _heat3d(self):
        """3D 히트맵 위젯. matplotlib가 무거워 처음 3D를 볼 때 불러옵니다 (없으면 None)."""
        if self.heat3d is None and self.has_3d:
            try:
                from .heat3d import Heat3DView
            except ImportError as e:
                self.has_3d = False
                self.log(WARN, '화면', f'3D 히트맵을 띄우지 못했습니다: {e}')
                return None
            self.heat3d = Heat3DView()
            self.stack.addWidget(self.heat3d)
        return self.heat3d

    def _set_dim(self, i):
        """히트맵 2D (그림) / 3D (곡면, 끌어서 돌리기)."""
        self.dim = i
        self._set_view(self.view)

    def _set_kind(self, i):
        self.kind = i
        self._refresh_canvas()

    def _set_tab(self, i):
        """오른쪽 탭 (TAB_*). 수동 조작 탭을 떠나면 수동 조작을 끕니다 (움직이는 중이면 멈춤)."""
        if self.side_tab == TAB_MANUAL and i != TAB_MANUAL:
            self._disarm('다른 탭으로 옮겨서 수동 조작을 껐어요')
        self.side_tab = i
        self.tab_buttons[i].setChecked(True)            # 코드에서 바꿔도 탭 표시가 맞게
        self.side_stack.setCurrentIndex(TAB_PAGE[i])
        if i in (TAB_NOW, TAB_DETAIL):
            self._refresh_side()
        elif i == TAB_MANUAL:
            self._refresh_manual()

    def _set_filter(self, i):
        self.log_level = None if i == 0 else i - 1
        self.log_view.clear()
        shown = [e for e in self.logs if self.log_level is None or e[1] == self.log_level]
        for e in shown[-LOG_LINES:]:
            self.log_view.appendHtml(self._log_html(e))

    def _select(self, cell):
        """칸 고르기. cell = (행, 열). 점 상세 탭으로 바꿔 그 칸을 보여 줍니다."""
        self.canvas.selected = cell
        self.canvas.refresh()
        if self.view == 1 and self.dim:
            self._refresh_canvas()              # 3D에도 고른 칸 표시
        self._set_tab(TAB_DETAIL)
        if cell in DENSE_ORDER:
            self.table.selectRow(DENSE_ORDER[cell])

    def _view_sheet(self, item):
        if item not in self.records:
            return
        self.view_item = item
        self.follow = item == self.live_item
        self._rebuild_chips()
        self._refresh_view()

    # ================================================================ 수동 조작
    def _confirm(self, title, text):
        return QMessageBox.question(self, title, text) == QMessageBox.Yes

    def _support(self):
        fn = getattr(self.backend, 'manual_support', None)
        return fn() if fn else {'joints': False, 'gripper': False,
                                'note': '이 백엔드는 수동 조작을 지원하지 않아요'}

    def _manual_block(self):
        """수동 조작을 못 하는 이유 (할 수 있으면 None). 작동 중 · 리셋으로 홈에 가는 중이면 안 됨."""
        sup = self._support()
        st = self.cell['state']
        if not (sup['joints'] or sup['gripper']):
            return sup.get('note') or '수동 조작을 쓸 수 없어요'
        if not self.link_ok:
            return '로봇과 연결이 끊겼어요'
        if self.resetting:
            return '리셋으로 홈에 가는 중이에요'
        if st not in MANUAL_STATES:
            return f'{STATE_TEXT[st]}에는 못 써요 (대기 · 일시정지 · 오류 · 비상정지에서만)'
        return None

    def _manual_q(self):
        """지금 관절 각도 (°, J1~J6). joint_states가 JOINT_STALE_S 넘게 안 왔으면 None."""
        m = self.joint_msg
        if m is None or time.monotonic() - self.joint_rx > JOINT_STALE_S:
            return None
        q = self._joint_values(m)[0]
        if len(q) < 6 or not all(math.isfinite(v) for v in q):
            return None
        return [math.degrees(v) for v in q]

    def _joint_block(self):
        why = self._manual_block()
        if why:
            return why
        if not self.manual_armed:
            return '수동 조작 켜기를 먼저 누르세요'
        if not self._support()['joints']:
            return self._support().get('note') or '관절을 움직일 수 없어요'
        if self._manual_q() is None:
            return '관절 값이 안 와요 (/dsr01/joint_states)'
        return None

    def _grip_block(self):
        why = self._manual_block()
        if why:
            return why
        if not self.manual_armed:
            return '수동 조작 켜기를 먼저 누르세요'
        if not self._support()['gripper']:
            return self._support().get('note') or '그리퍼를 움직일 수 없어요'
        return None

    def _manual_busy(self):
        return self.joint_moving or time.monotonic() - self.manual_sent_t < MANUAL_SETTLE_S

    def _manual_call(self, name, fn):
        """
        수동 명령 하나를 보냅니다.

        실제 셀은 응답을 기다리는 동안에도 화면이 돌아서 (비상정지가 눌리게), 그 사이 또 누른
        관절 · 그리퍼 명령은 보내지 않습니다.
        """
        if self.manual_calling:
            self._say('앞 명령의 응답을 기다리는 중이에요')
            return False
        self.manual_calling = True
        try:
            return self._call(name, fn, '수동 조작', WARN)
        finally:
            self.manual_calling = False

    def _arm(self, on):
        """수동 조작 켜기 / 끄기."""
        if not on:
            self._disarm('수동 조작을 껐어요')
            return
        why = self._manual_block()
        if why:
            self.arm_btn.setChecked(False)
            self._say(f'수동 조작을 켤 수 없어요: {why}')
        else:
            self.manual_armed, self.manual_moved = True, False
            self.armed_state = self.cell['state']
            self.manual_target = [None] * 6
            self.log(INFO, '수동 조작', '수동 조작을 켰어요 (작업 시작 · 리셋은 끌 때까지 막힘)')
            self._say('수동 조작 켜짐 · 작업 시작 · 리셋은 끄면 다시 눌려요', bad=False)
        self._apply_buttons()
        self._refresh_manual()

    def _disarm(self, why, stop=True):
        """수동 조작을 끕니다. stop이면 수동으로 보낸 이동이 아직 움직이는 중일 때 정지를 보냅니다."""
        if not self.manual_armed:
            return
        self.manual_armed = False
        self.arm_btn.setChecked(False)
        if stop and self.manual_moved and self._manual_busy():
            self._call('정지', self.backend.stop_motion, '수동 조작', WARN)
        self.manual_moved = False
        self.manual_target = [None] * 6
        self.grip_target = None
        self.log(INFO, '수동 조작', why)
        self._apply_buttons()
        self._refresh_manual()

    def _check_manual(self):
        """
        셀 상태가 바뀌면 (대기 → 오류도) 수동 조작을 끕니다. 다시 쓰려면 다시 켜야 합니다.

        정지는 보내지 않습니다: 셀이 로봇을 움직이기 시작했을 수 있음.
        """
        if self.manual_dirty and self.cell['state'] in (READY, RUNNING):
            self.manual_dirty = False           # 리셋으로 홈 → 대기 (또는 다른 곳에서 재개됨)
            self._apply_buttons()
        if self.manual_armed:
            why = self._manual_block()
            if why is None and self.cell['state'] != self.armed_state:
                why = f"상태가 {STATE_TEXT[self.cell['state']]}(으)로 바뀌었어요"
            if why:
                self._disarm(f'수동 조작을 자동으로 껐어요: {why}', stop=False)
        self._refresh_manual()

    def _set_manual_speed(self, i):
        self.manual_speed = i

    def _nudge(self, k, d):
        q = self._manual_q()
        if q is not None:
            self._move_joint(k, q[k] + d)
        else:
            self._say(f'움직일 수 없어요: {self._joint_block() or "관절 값이 안 와요"}')

    def _slider_moved(self, k, value):
        """끄는 동안 목표 각도를 보여 줍니다 (놓을 때 움직임)."""
        _m, slider, _p, _a, target = self.joint_ctrls[k]
        if slider.isSliderDown():
            target.setText(f'→ {value / 10:+.1f}°')
            target.setStyleSheet(f'color:{BLUE_TEXT};font-size:14px;font-weight:bold;')

    def _slider_released(self, k):
        self._move_joint(k, self.joint_ctrls[k][1].value() / 10)

    def _typed(self, box, lo, hi, unit):
        """입력 칸의 수 (범위 밖 · 숫자 아님이면 안내하고 None). 범위 밖은 자르지 않고 되묻습니다."""
        try:
            v = float(box.text().replace(',', '.'))
        except ValueError:
            self._say('숫자를 넣고 Enter를 누르세요')
            return None
        if not lo <= v <= hi:
            self._say(f'범위 밖이에요: {lo:g} ~ {hi:g} {unit}')
            box.selectAll()
            return None
        return v

    def _joint_typed(self, k):
        lo, hi = JOINT_LIMITS_DEG[k]
        box = self.joint_entries[k]
        v = self._typed(box, lo, hi, '°')
        if v is not None and self._move_joint(k, v):
            box.clear()

    def _grip_typed(self):
        v = self._typed(self.grip_entry, GRIP_CLOSE_MM, GRIP_OPEN_MM, 'mm')
        if v is not None and self._grip(v):
            self.grip_entry.clear()

    def _move_joint(self, k, deg):
        """관절 k를 deg(°)로. 다른 관절은 지금 각도 그대로 보냅니다 (두산 move_joint, 비동기)."""
        why = self._joint_block()
        if why is None and self._manual_busy():
            why = '움직이는 중이에요. 멈춘 뒤 다시 하세요'
        if why:
            self._say(f'움직일 수 없어요: {why}')
            self._refresh_manual()                      # 슬라이더를 지금 각도로 되돌림
            return False
        lo, hi = JOINT_LIMITS_DEG[k]
        q = self._manual_q()
        deg = min(hi, max(lo, deg))
        delta = deg - q[k]
        if abs(delta) < 0.05:
            self._refresh_manual()
            return True                                 # 이미 그 각도
        name = JOINTS[k]
        if abs(delta) > MANUAL_BIG_DEG and not self._confirm(
                '크게 움직여요', f'{name}을 {q[k]:+.1f}° → {deg:+.1f}° ({delta:+.1f}°) 움직일까요?\n'
                '로봇 주변에 사람 · 물건이 없는지 확인하세요.'):
            self._refresh_manual()
            return False
        pos = list(q)
        pos[k] = deg
        vel = MANUAL_SPEEDS[self.manual_speed][1]
        sent = self._manual_call(f'{name} {q[k]:+.1f}° → {deg:+.1f}° ({vel:.0f}°/s)',
                                 lambda: self.backend.move_joints(pos, vel, vel * 2))
        if sent:
            self.manual_target[k] = deg
            self.manual_sent_t = time.monotonic()
            self.manual_moved = True
            self._mark_dirty()
        self._refresh_manual()
        return sent

    def _at_home(self):
        q = self._manual_q()
        return q is not None and all(abs(a - b) <= HOME_TOL_DEG
                                     for a, b in zip(q, HOME_JOINTS_DEG))

    def _manual_away(self):
        """수동으로 움직인 뒤 아직 홈이 아님 (또는 홈 위치로가 가는 중): 재개를 막습니다."""
        return self.manual_dirty and (self._home_busy() or not self._at_home())

    def _home_busy(self):
        fn = getattr(self.backend, 'home_status', None)
        return bool(fn and fn()[0])

    def _manual_home(self):
        """홈 위치로: (낮으면) z 220mm로 수직 상승 → 홈 관절 → /motion/home (확인 · RG2 열기)."""
        why = self._joint_block()
        if why is None and (self._manual_busy() or self._home_busy()):
            why = '움직이는 중이에요. 멈춘 뒤 다시 하세요'
        if why is None and not hasattr(self.backend, 'go_home'):
            why = '이 백엔드는 홈 위치로를 지원하지 않아요'
        if why:
            self._say(f'홈으로 갈 수 없어요: {why}')
            return False
        if not self._confirm('홈 위치로', 'TCP z가 220mm보다 낮으면 220mm 높이로 똑바로 올린 뒤 '
                             '홈 자세로 가고 RG2를 열어요.\n'
                             '시트 · 펜을 쥐고 있으면 먼저 빼 두세요. 로봇 주변에 사람 · 물건이 없나요?'):
            return False
        sent = self._manual_call('홈 위치로', self.backend.go_home)
        if sent:
            self.manual_sent_t = time.monotonic()
            self.manual_moved = True
            self.home_was_busy = True
            self._mark_dirty()
        self._apply_buttons()
        self._refresh_manual()
        return sent

    def _manual_stop(self):
        self._call('정지', self.backend.stop_motion, '수동 조작', WARN)
        self.manual_target = [None] * 6
        self._refresh_manual()

    def _mark_dirty(self):
        """대기가 아닐 때 수동으로 움직이면 멈춘 작업을 그 자리에서 이어 할 수 없음: 재개를 막습니다."""
        if self.cell['state'] != READY and not self.manual_dirty:
            self.manual_dirty = True
            self.log(WARN, '수동 조작', '작업이 멈춘 동안 수동으로 움직였어요. 홈 위치로를 누른 뒤 재개하세요 '
                     '(또는 리셋)')
            self._apply_buttons()

    def _grip_now(self):
        """지금 그리퍼 폭 (mm). /onrobot_joint_states가 JOINT_STALE_S 넘게 안 왔으면 None."""
        g = self.grip_msg
        if (g is None or not g.get('position') or not math.isfinite(g['position'][0])
                or time.monotonic() - self.grip_rx > JOINT_STALE_S):
            return None
        return grip_width_mm(g['position'][0])

    def _grip_nudge(self, d):
        now = self._grip_now()
        base = now if self.grip_target is None else self.grip_target
        if base is None:
            self._say('그리퍼 폭 값이 안 와요 (/onrobot_joint_states). 열기 · 닫기 버튼을 쓰세요')
            return
        self._grip(base + d)

    def _grip_slider_moved(self, value):
        if self.grip_slider.isSliderDown():
            self.grip_goal.setText(f'→ {value / 10:.0f} mm')
            self.grip_goal.setStyleSheet(f'color:{BLUE_TEXT};font-size:14px;font-weight:bold;')

    def _grip(self, width):
        """그리퍼를 width(mm)로. 대기가 아닐 때 여는 쪽이면 (시트 · 펜을 떨어뜨릴 수 있어) 묻습니다."""
        why = self._grip_block()
        if why:
            self._say(f'그리퍼를 움직일 수 없어요: {why}')
            self._refresh_manual()
            return False
        width = min(GRIP_OPEN_MM, max(GRIP_CLOSE_MM, width))
        now = self._grip_now()
        if now is not None and abs(width - now) < 0.5:
            self._refresh_manual()
            return True                                 # 이미 그 폭
        opening = width > now if now is not None else width > GRIP_CLOSE_MM
        st = self.cell['state']
        if opening and st != READY and not self._confirm(
                '그리퍼 열기', f'{STATE_TEXT[st]} 상태예요. 시트나 펜을 잡고 있으면 떨어져요.\n'
                f'그리퍼를 {width:.0f} mm로 열까요?'):
            self._refresh_manual()
            return False
        sent = self._manual_call(f'그리퍼 {"열기" if opening else "닫기"} ({width:.0f} mm)',
                                 lambda: self.backend.gripper_move(width))
        if sent:
            self.grip_target = width
            self._mark_dirty()
        self._refresh_manual()
        return sent

    def _refresh_manual(self):
        """수동 조작 탭 (보일 때만). 슬라이더는 끄는 중이 아니면 지금 각도를 따라갑니다."""
        if self.side_tab != TAB_MANUAL:
            return
        why = self._manual_block()
        armed = self.manual_armed
        busy = self._manual_busy()
        if why:
            status = (f'<b style="color:{RED}">수동 조작을 쓸 수 없어요</b> '
                      f'<span style="color:{TEXT}">· {why}</span>')
        elif not armed:
            status = (f'<b style="color:{TEXT}">수동 조작 꺼짐</b> <span style="color:{MUTED}">· '
                      '켜면 슬라이더 · 그리퍼 버튼이 로봇을 움직여요</span>')
        else:
            status = (f'<b style="color:{AMBER}">● 수동 조작 켜짐</b> <span style="color:{TEXT}">· '
                      f'{"움직이는 중" if busy else "멈춤"} · 작업 시작 · 재개 · 리셋 막힘</span>')
        st = self.cell['state']
        if why is None and st == ESTOP:
            status += (f'<br><span style="color:{MUTED};font-size:14px">컨트롤러 실물 비상정지가 눌려 '
                       '있으면 로봇이 움직이지 않아요 (명령이 실패로 나와요)</span>')
        if self.manual_dirty and st == PAUSED:
            if self._manual_away():
                status += (f'<br><span style="color:{RED};font-size:14px">일시정지 중에 수동으로 움직였어요 → '
                           '홈 위치로를 누르면 재개할 수 있어요</span>')
            else:
                status += (f'<br><span style="color:{GREEN};font-size:14px">홈에 있어요 → '
                           '수동 조작을 끄고 재개하세요</span>')
        hb = getattr(self.backend, 'home_status', None)
        if hb and hb()[1]:
            status += f'<br><span style="color:{MUTED};font-size:14px">⌂ {hb()[1]}</span>'
        self.manual_status.setText(status)
        self.manual_status.setStyleSheet(
            f'background:{RED_SOFT if why else "#FEF3C7" if armed else PANEL2};'
            f'border:1px solid {RED if why else AMBER if armed else LINE};border-radius:8px;'
            'padding:6px 10px;font-size:16px;')
        self.arm_btn.setEnabled(armed or why is None)
        self.arm_btn.setChecked(armed)
        self.arm_btn.setText('수동 조작 끄기' if armed else '수동 조작 켜기')
        self.mspeed_buttons[self.manual_speed].setChecked(True)
        self.mstop_btn.setEnabled(armed and self._support()['joints'])
        self.mhome_btn.setEnabled(self._joint_block() is None and not self._home_busy()
                                  and hasattr(self.backend, 'go_home'))
        q = self._manual_q()
        usable = self._joint_block() is None
        for k, (minus, slider, plus, angle, target) in enumerate(self.joint_ctrls):
            for w in (minus, slider, plus, self.joint_entries[k]):
                w.setEnabled(usable)
            angle.setText(f'{q[k]:+.1f}°' if q else '-')
            if slider.isSliderDown():
                continue
            if q:
                slider.blockSignals(True)
                slider.setValue(round(q[k] * 10))
                slider.blockSignals(False)
            t = self.manual_target[k]
            if t is not None and q and abs(q[k] - t) < 0.3 and not busy:
                t = self.manual_target[k] = None            # 도착
            target.setText('' if t is None else f'목표 {t:+.1f}°')
            target.setStyleSheet(f'color:{BLUE_TEXT};font-size:14px;')
        grip_ok = self._grip_block() is None
        for w in (*self.grip_ctrls, self.grip_entry, self.grip_open_btn, self.grip_close_btn):
            w.setEnabled(grip_ok)
        w = self._grip_now()
        self.grip_width.setText('-' if w is None else f'{w:.0f} mm')
        if not self.grip_slider.isSliderDown():
            if w is not None:
                self.grip_slider.blockSignals(True)
                self.grip_slider.setValue(round(w * 10))
                self.grip_slider.blockSignals(False)
            g = self.grip_target
            moving = '움직이는 중' in self._grip_html()
            if g is not None and w is not None and abs(w - g) < 1.5 and not moving:
                g = self.grip_target = None                 # 도착 (잡은 물건이 있으면 그 폭에서 멈춤)
            self.grip_goal.setText('' if g is None else f'목표 {g:.0f} mm')
            self.grip_goal.setStyleSheet(f'color:{BLUE_TEXT};font-size:14px;')
        self.mgrip_text.setText(f'<span style="color:{MUTED}">상태</span> {self._grip_html()}')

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
        self.current_pos = self.current_msg = self.live = None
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
            if prev['state'] == READY and new == RUNNING:
                self.notice = None              # 작업 시작: 지난 안내(빈 칸 · 시작 막힘)는 끝
            self.log(ERR if new in (ERROR, ESTOP) else INFO, '상태',
                     f"{STATE_TEXT[prev['state']]} → {STATE_TEXT[new]}")
        step_changed = s['step'] and (s['step'] != prev['step'] or s['item_id'] != prev['item_id'])
        if step_changed:
            self.log(INFO, '단계', f"{step_no(s['step'])}. {step_text(s['step_name'])} · "
                     f"시트 #{s['item_id']}")
            if s['step'] == 1:
                self.log(INFO, '투입·배출', f"투입 시작 · {s['slot']}번 칸 · 시트 #{s['item_id']}")
            elif s['step'] == 10:
                self.log(INFO, '투입·배출', f"배출 시작 · 시트 #{s['item_id']}")
        n = self._reseat(s)
        if n and n != self._reseat(prev):
            self.log(INFO, '측정', f"시트 #{s['item_id']} {n}번 점 뒤: 스폰지가 밀린 만큼 시트를 +x → +y로 "
                     '다시 밀어 맞춰요 (투입 정렬처럼, 끝나면 이어서 눌러요)')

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
        if s['step'] not in (4, 5, 6) and self.current_pos is not None:
            self.current_pos = None
            self._refresh_canvas()
        elif step_changed and (s['step'] == 4 or prev['step'] == 4):
            self._refresh_canvas()          # 4단계 시작 · 끝: 지금 누르는 칸 표시
        self._refresh_strip()
        self._apply_buttons()
        self._update_clock()
        self._refresh_link()
        self._refresh_side()
        self._refresh_times()
        self._check_manual()

    def on_point(self, m):
        """/inspection/point. 고밀도 121점(CHECK9, point_idx -1)만 씁니다. 칸은 좌표로 찾습니다."""
        rec = self._rec(m['item_id'])
        cell = dense_cell(m['x_mm'], m['y_mm']) if m['kind'] == CHECK9 else None
        if cell is None or m['point_idx'] > 0:
            self._other_point(rec, m)
            return
        if cell == DENSE_GRID[0][:2] and rec['points']:
            self._restart_inspect(rec, '측정 재시작')        # 1번 점이 다시 옴 (다른 곳에서 재개 등)
        n = DENSE_ORDER[cell] + 1
        e = dict(m, number=n, cell=cell)
        rec['points'][cell] = e
        self.current_pos = (m['x_mm'], m['y_mm'])
        self.current_msg = e
        self.live = None                    # 실시간 값은 다음 점부터 (백엔드도 새로 셈)
        self.db.point(m)
        if not m['ok']:
            self.log(WARN, '측정', f"시트 #{m['item_id']} {n}번 점 측정 실패 (ok = false)")
        if m['item_id'] == self.view_item:
            self._refresh_canvas()
            self._refresh_points()
        if m['item_id'] in (self.view_item, self.live_item):
            self._refresh_side()            # 현재 점은 작업 중인 시트를 보여 줌

    def _other_point(self, rec, m):
        """
        121점이 아닌 점. 판정 뒤 오는 27점(가까운 점 값, 힘 0)은 화면이 쓰지 않으니 조용히 버립니다.

        그 밖의 점(힘이 있는 PRESS27, 격자 밖 CHECK9)은 검사 노드가 27점 방식(scan_method:=press27)으로
        도는 것이라 시트마다 한 번 알립니다.
        """
        if m['kind'] == PRESS27 and m['force_n'] == 0.0:
            return
        if not rec['other_warned']:
            rec['other_warned'] = True
            self.log(WARN, '측정', f"시트 #{m['item_id']}: 고밀도 121점이 아닌 점을 받았어요. 검사 노드가 "
                     '27점 방식으로 도는 것 같아요 (cell.launch에 scan_method:=dense 필요). '
                     '이 화면은 고밀도만 보여 줘요')

    def on_judged(self, r):
        """측정이 끝나는 순간의 판정. 기공 칸이 등급 색으로 바뀝니다."""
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
        for kind in (STIFFNESS, THICKNESS):
            # 121점 값으로 그려 파일로만 저장합니다 (화면은 볼 때 다시 그림)
            self.db.heatmap(r['item_id'], kind,
                            render_heatmap(heat_values(rec['points'], kind), kind, r['marks']))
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
        if self.web_state is not None and self.web_state.active():
            self._web_sample(m)

    def _web_sample(self, m):
        """
        웹 시뮬레이션 재생용 자세 하나: [시각, J1~J6 rad, RG2 손가락 rad, 단계, 수동 조작 0/1 (, 펜 닿음 0/1: 실제 셀만)].

        관절이 올 때마다 (실제 셀 10 Hz) 넘겨, 웹이 0.25초 읽기 사이의 움직임도 그대로 그립니다.
        손가락은 마지막 그리퍼 값 (JOINT_STALE_S 넘으면 None). 관절이 모자라면 넘기지 않음.
        """
        q = self._joint_values(m)[0]
        if not q or len(q) < 6 or not all(math.isfinite(v) for v in q[:6]):
            return
        g, finger = self.grip_msg, None
        if g and g.get('position') and time.monotonic() - self.grip_rx <= JOINT_STALE_S:
            v = g['position'][0]
            finger = round(v, 5) if v is not None and math.isfinite(v) else None
        step = int(self.cell.get('step') or 0)
        sample = [round(time.time(), 3), *[round(v, 5) for v in q[:6]], finger, step,
                  int(self.manual_armed)]
        t = getattr(self.backend, 'pen_down_t', None)     # 실제 셀만: 마킹 힘으로 본 펜 닿음
        if t is not None:
            sample.append(int(step == 8 and time.monotonic() - t < PEN_DOWN_S))
        self.web_state.push_sample(sample)

    def on_probe(self, snap):
        """
        지금 누르는 점의 실시간 최대 힘 · 누른 깊이 (RT 토픽을 백엔드가 세어 0.1초마다, live.py).

        현재 점 탭, 또는 점 상세가 그 칸을 보여 줄 때만 다시 씁니다 (웹은 자기 주기에 읽어 감).
        """
        self.live = dict(snap, rx=time.monotonic())
        if self.side_tab == TAB_NOW:
            self._refresh_side()
        elif self.side_tab == TAB_DETAIL and self.view_item == self.live_item:
            cell = self.canvas.selected
            if cell is not None and cell == self._pressing(self.records.get(self.view_item)):
                self._refresh_side()

    def _live_now(self):
        lv = self.live
        return lv if lv is not None and time.monotonic() - lv['rx'] < LIVE_STALE_S else None

    def _live_items(self):
        """지금 누르는 칸의 줄: 상태 · 최대 힘 · 누른 깊이 (실시간, 점이 오면 그 값으로 바뀜)."""
        lv = self._live_now()

        def now(text):
            return f'<span style="color:{P_NOW_LINE}">{text}</span>'

        def muted(text):
            return f'<span style="color:{MUTED}">{text}</span>'

        if lv is None:
            return [('측정', now('지금 누르는 중')),
                    ('최대 힘', muted('실시간 값 기다리는 중')), ('누른 깊이', muted('-'))]
        if not lv['pressed']:
            return [('측정', now('실시간 · 내려가는 중 (접촉 전)')),
                    ('최대 힘', muted('접촉 전')), ('누른 깊이', muted('접촉 전'))]
        f, d, cur = lv['max_force'], lv['depth'], lv['force']
        small = f'color:{MUTED};font-size:14px'
        return [('측정', now('실시간 · ' + ('누르는 중' if lv['contact'] else '올라가는 중'))),
                ('최대 힘', f'{f:.1f} N &nbsp;{meter(f / FORCE_BAR_N, BLUE)} '
                 f'<span style="{small}">지금 {cur:.1f} N</span>'),
                ('누른 깊이', f'{d:.1f} mm &nbsp;{meter(d / DEPTH_MM, BLUE)} '
                 f'<span style="{small}">/ {DEPTH_MM:.0f} mm</span>')]

    def on_motion(self, m):
        """손끝 속도 (실제 셀 5 Hz, 데모 10 Hz). 아래 바 도움말 왼쪽에 바로 적습니다."""
        now = time.monotonic()
        for k, v in m.items():
            self.motion[k] = (v, now)
        self._refresh_motion()

    def _motion_value(self, key):
        v = self.motion.get(key)
        return v[0] if v is not None and time.monotonic() - v[1] < MOTION_STALE_S else None

    def _refresh_motion(self):
        value = speed_text(self._motion_value('speed_mm_s'))
        color = BAR_TEXT if value != '-' else BAR_MUTED
        self.speed_text.setText(f'<span style="color:{BAR_MUTED};font-size:14px">속도</span> '
                                f'<b style="color:{color};font-size:17px">{value}</b>')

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
            # 멈추지 않는 경고(빈 칸 · 시작 막힘 · 재시도 · 건너뜀 · 수작업 · 미표시)도 할 일을 띄움
            n = notice(a['code'], a['message'], self.cell.get('slot') or 0)
            if n is not None:
                self.notice = (n[0], n[1], time.monotonic())
            self.db.alarm(a)
            sheet = f" (시트 #{a['item_id']})" if a['item_id'] else ''
            self.log(a['level'], '알람', f"{a['code']} {a['message']}{sheet}")
            if a['level'] == ERR:
                self.resetting = False      # 리셋 실패(홈 이동 안 됨) · 비상정지
                self._apply_buttons()
                self._set_tab(TAB_ALARM)
        self._refresh_alarms()
        self._refresh_guide()

    def on_sheet_cleared(self, item):
        rec = self.records.get(item)
        if rec is not None:
            rec.update(points={}, result=None, final=False, done=False, grade=None)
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
            self._check_manual()
            self._refresh_guide()
        elif self.notice is not None and self.cell['state'] == RUNNING:
            self._refresh_guide()               # 60초 지나면 안내를 내림
        self._refresh_link()
        self._update_clock()
        if self.manual_dirty:                      # 홈 도착 · 홈 위치로 끝 → 재개 버튼 다시
            away = self._manual_away()
            if away != getattr(self, '_away_was', None):
                self._away_was = away
                self._apply_buttons()
            if self.home_was_busy and not self._home_busy():
                self.home_was_busy = False
                note = self.backend.home_status()[1]
                self.log(INFO if '도착' in note else WARN, '수동 조작', note or '홈 위치로 끝')
                self._refresh_manual()
        self._refresh_manual()                      # 보일 때만: 관절 각도 · 그리퍼 폭
        if self.times.isVisible() and self.view_item == self.live_item:
            self._refresh_times()
        if self.robot_win.isVisible():
            self._refresh_robot()
        for frame in self.popups:                   # 글이 바뀌어 높이가 달라진 팝업
            self._refit(frame)
        self._refresh_motion()                      # 끊기면 '-'
        web = self.web_state is not None and self.web_state.active()
        if hasattr(self.backend, 'torque_wanted'):   # 두산 토크 서비스는 토크가 보일 때만 물음
            self.backend.torque_wanted = web or self.robot_win.isVisible()
        if hasattr(self.backend, 'live'):            # 실시간 최대 힘 · 깊이는 측정(4단계)에서만 셈
            self.backend.live.wanted = self.cell['step'] == 4
        self.ticks += 1
        if web and self.ticks % WEB_EVERY == 0:      # 아무도 안 보면 웹 값을 만들지 않음
            self._push_web()
        if self.side_grow_t is not None:            # 글이 짧아진 채 그대로면 여기서 키움
            self._fit_side(self.side_html, again=True)

    # ================================================================ 웹 화면
    def _queue(self):
        """
        대기열: slot_count칸. 이번 작업의 시트를 들어온 순서대로 1번부터 채웁니다.

        작업완료 = 배출까지 끝남, 진행중 = 지금 하는 시트, 그 밖은 대기중. 시트가 slot_count보다
        많이 들어오면(투입대를 다시 채움) 칸이 늘어납니다.
        작업완료는 grade(글) · grade_code(pass · rework · fail · manual, 색), 지금 시트는
        live(running · paused · error · estop · manual: 셀 상태 · 수동 조작)와 stage(단계 묶음 · 단계).
        """
        ids = sorted(self.records)
        queue = []
        for k in range(max(self.slot_count, len(ids))):
            if k >= len(ids):
                queue.append({'no': k + 1, 'status': 'waiting'})
                continue
            rec = self.records[ids[k]]
            entry = {'no': k + 1, 'item_id': ids[k],
                     'status': 'done' if rec['done'] else 'running'}
            if rec['done']:
                entry['grade'] = GRADE_TEXT.get(rec['grade'], '-')
                entry['grade_code'] = GRADE_CODE_WEB.get(rec['grade'], 'none')
            elif ids[k] == self.cell['item_id']:
                entry['live'] = self._web_live()
                step = int(self.cell.get('step') or 0)
                stage = next((n for n, a, b in STAGES if a <= step <= b), '')
                entry['stage'] = f'{stage} · {step_no(step)}단계' if stage else ''
            queue.append(entry)
        return queue

    def _web_live(self):
        """지금 상태 (웹 글자 · 색): 수동 조작을 켰으면 manual, 아니면 셀 상태."""
        if self.manual_armed:
            return 'manual'
        return LIVE_CODE.get(self.cell['state'], 'running')

    def _work_seconds(self):
        """작업 경과 시간 (초, HMI 위 바의 '경과'와 같음: 일시정지 · 오류 중에는 멈춤)."""
        running = self.cell['state'] == RUNNING and self.clock.isValid()
        return (self.accum_ms + (self.clock.elapsed() if running else 0)) // 1000

    def _web_bar(self):
        """웹 머리줄 오른쪽: 핑 (HMI 연결 표시와 같은 /cell/state 지연 ms) · 연결 여부 · 작업 시간 (초)."""
        ping = round(self.latency) if self.link_ok and self.latency is not None else None
        return {'ping_ms': ping, 'link_ok': bool(self.link_ok),
                'work_s': int(self._work_seconds())}

    def _web_cell(self):
        """
        웹 시뮬레이션용 셀 값: 상태 · 단계 · 지금 시트 번호 · 펜으로 그릴 표시 (로봇 베이스 mm).

        marks = [[기호 (Mark.X 0 · TRI 1 · O 2), x, y, 크기]], 판정 뒤에만 있음. 시뮬레이션은
        단계로 펜 · 시트를 집고 놓는지 가리고, 페이지를 늦게 열었을 때 이미 그린 표시를 이 값으로 그림.
        reseat = 측정 중 시트를 다시 밀어 맞추는 동안 그 앞 점 번호 (44 · 66 · 88), 아니면 0.
        """
        s = self.cell
        rec = self.records.get(self.live_item) if s['item_id'] else None
        result = rec['result'] if rec else None
        marks = [[int(sym), round(float(x), 1), round(float(y), 1), round(float(size), 1)]
                 for sym, x, y, size in (result or {}).get('marks', [])]
        return {'state': int(s['state']), 'step': int(s.get('step') or 0),
                'item_id': int(s['item_id'] or 0), 'marks': marks,
                'manual': bool(self.manual_armed), 'live': self._web_live(),
                'reseat': self._reseat(s)}

    def _web_robot(self):
        """
        관절 6개 (각도 °, 토크 N·m, 수신 양호 여부) · 손끝 속도 · 그리퍼가 누르는 힘 · 손가락 관절 (rad).

        수신 양호(초록) = joint_states가 JOINT_STALE_S 안에 왔고 그 관절의 각도 · 토크가 모두 있음.
        토크가 두산 서비스의 1초 넘은 마지막 값(service_old)이면 불량(빨강)으로 봅니다.
        누르는 힘 = 지금 누르는 점의 실시간 힘 (RT 토픽, 영점 맞춘 Fz). 측정(4단계)에서만 있음.
        """
        m = self.joint_msg
        joints = [{'angle': None, 'torque': None, 'ok': False} for _ in range(6)]
        if m is not None and time.monotonic() - self.joint_rx <= JOINT_STALE_S:
            q, tau = self._joint_values(m)
            fresh_tau = m.get('effort_source') != 'service_old'
            for k, j in enumerate(joints):
                if q and math.isfinite(q[k]):
                    j['angle'] = round(math.degrees(q[k]), 1)
                if tau is not None and tau[k] is not None and math.isfinite(tau[k]):
                    j['torque'] = round(tau[k], 2)
                j['ok'] = j['angle'] is not None and j['torque'] is not None and fresh_tau

        def finite(v):
            return v if v is not None and math.isfinite(v) else None

        lv = self._live_now()
        press = finite(lv['force']) if lv else None
        speed = finite(self._motion_value('speed_mm_s'))
        g = self.grip_msg               # RG2 손가락 관절 (rad): 웹 시뮬레이션이 그리퍼를 벌림
        finger = None
        if g and g.get('position') and time.monotonic() - self.grip_rx <= JOINT_STALE_S:
            finger = finite(g['position'][0])
        return {'joints': joints, 'torque_ref': list(TORQUE_REF),
                'speed_mm_s': None if speed is None else round(speed, 1),
                'press_n': None if press is None else round(max(0.0, press), 1),
                'finger': None if finger is None else round(finger, 4)}

    def _push_web(self):
        self.web_state.set_data(
            state_text=STATE_TEXT[self.cell['state']], queue=self._queue(),
            cell=self._web_cell(), robot=self._web_robot(), bar=self._web_bar(),
            chart=self._web_chart())

    def _apply_buttons(self):
        st, ok = self.cell['state'], self.link_ok
        armed = self.manual_armed             # 수동 조작 중에는 셀이 로봇을 움직이지 않게
        self.start_btn.setEnabled(ok and st == READY and not armed)
        self.slots_box.setEnabled(st == READY)     # 투입대 칸은 대기 상태에서만
        homing = self.resetting
        stuck = st == PAUSED and (armed or self._manual_away())   # 수동 조작 중 · 홈 오기 전 재개 안 함
        self.pause_btn.setEnabled(ok and st in (RUNNING, PAUSED) and not homing and not stuck)
        self.pause_btn.setText('재개' if st == PAUSED else '일시정지')
        self.reset_btn.setEnabled(ok and st in (PAUSED, ERROR, ESTOP) and not homing and not armed)
        tip = '리셋: 홈으로 가는 중이에요. 끝나면 작업 시작을 누르세요' if homing else ''
        manual_tip = '수동 조작을 끄면 눌려요 (수동 조작 탭)' if armed else ''
        self.start_btn.setToolTip(manual_tip)
        if st == PAUSED and self._manual_away() and not armed:
            manual_tip = '수동으로 움직였어요. 수동 조작 탭에서 홈 위치로를 누른 뒤 재개하세요'
        self.pause_btn.setToolTip(tip or (manual_tip if st == PAUSED else ''))
        self.reset_btn.setToolTip(tip or manual_tip)
        self._refresh_guide()
        self.logout_btn.setEnabled(st == READY)
        self.logout_btn.setToolTip('' if st == READY else '로봇 작동 중에는 로그아웃할 수 없습니다')

    def _refresh_guide(self):
        s = self.cell
        open_ = [a for a in self.alarms if not a['resolved']]
        alarm = open_[-1]['message'] if open_ else ''
        code = open_[-1]['code'] if open_ else ''
        if s['state'] == PAUSED:                 # 일시정지 이유: 그 뒤 마지막 알람이 충돌이면
            recent = [a for a in self.alarms if a['code'] == 'EX-10']
            if recent and recent[-1] is self.alarms[-1]:
                code = 'EX-10'
        g = guide(s['state'], s.get('step') or 0, s.get('slot') or 0, alarm, code)
        warn = False
        if not self.link_ok:
            g = ('연결 끊김 · 이렇게 하세요',
                 f'task_manager의 상태(/cell/state)가 {LINK_TIMEOUT:.0f}초 넘게 안 와요. 버튼이 '
                 '먹지 않을 수 있어요.\n→ T2 터미널에서 셀이 켜져 있는지, 같은 ROS_DOMAIN_ID(52)인지 '
                 '확인하세요. 셀이 돌던 중이면 로봇을 지켜보고, 필요하면 티치 펜던트로 멈추세요.')
        if g is None and self.notice is not None and s['state'] in (READY, RUNNING):
            title, text, t = self.notice
            if s['state'] == READY or time.monotonic() - t < NOTICE_S:
                g, warn = (f'안내 · {title}', text), True
            else:
                self.notice = None
        self.guide.setVisible(g is not None)
        if g is None:
            return
        title, text = g
        if s['state'] == PAUSED and self._manual_away():     # 재개 전 홈으로
            title = '일시정지 중 수동으로 움직였어요 · 홈 위치로 → 재개'
            text = ('멈춘 자리에서 바로 이어 하면 위험해서, 홈에 올 때까지 재개를 막아요. 쥔 시트 · 펜은 빼서 '
                    '제자리(시트는 그 단계 자리, 펜은 펜꽂이)에 두고, 수동 조작 탭의 홈 위치로를 누른 뒤 '
                    '수동 조작을 끄고 재개하세요. 처음부터 하려면 리셋하세요.')
        color = AMBER if s['state'] == PAUSED or warn else RED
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

    @staticmethod
    def _reseat(s):
        """측정 중 시트를 다시 밀어 맞추는 동안이면 그 앞 점 번호 (44 · 66 · 88), 아니면 0."""
        return reseat_after(s.get('detail')) if s.get('step') == 4 else 0

    def _refresh_strip(self):
        s = self.cell
        if s['item_id']:
            step = f"{step_no(s['step'])}. {step_text(s['step_name'])}" if s['step'] else '대기'
            if self._reseat(s):
                step += ' · 시트 다시 밀어 맞춤'
            slot = f" · {s['slot']}번 칸" if s['slot'] else ''
            self.item_text.setText(f"시트 #{s['item_id']}{slot} · {step}   ")
        else:
            self.item_text.setText('')
        if self.link_ok:
            self.detail_text.setText('')
        else:
            self.detail_text.setText('로봇과 연결이 끊겼습니다. 화면 비상정지가 전달되지 않을 수 있으니 '
                                     '컨트롤러의 비상정지 버튼을 사용하세요.')
            self.detail_text.setStyleSheet(f'color:{RED};font-size:17px;font-weight:bold;')

    def _update_clock(self):
        sec = self._work_seconds()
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
        self.result_view.set_result(rec)
        self._refresh_banner()
        self._refresh_canvas()
        self._refresh_side()
        self._refresh_points()
        self._refresh_times()

    def _pressing(self, rec):
        """지금 누르는 칸 (행, 열): 4단계에서 누른 순서상 아직 안 잰 첫 칸. 아니면 None."""
        if (not rec or rec['result'] or self.cell['step'] != 4
                or self.cell['item_id'] != rec['item']):
            return None
        return next(((r, c) for r, c, _x, _y in DENSE_GRID if (r, c) not in rec['points']), None)

    def _heat_placeholder(self, rec):
        """히트맵이 비었을 때 안내. 두께가 전부 NaN이면 기다려도 안 나오므로 이유를 알려 줍니다."""
        if self.kind == STIFFNESS:
            return f'측정값이 모이면 히트맵이 나와요\n강성은 테두리 · 안쪽 묶음마다 {MIN_GROUP}점부터 보여요'
        got = [m for m in rec['points'].values() if m['ok']] if rec else []
        if got and not any(math.isfinite(m['contact_z_mm']) for m in got):
            return '두께 값이 오지 않아요 (검사 노드가 contact_z_mm을 NaN으로 보냄)\n강성 히트맵은 볼 수 있어요'
        return '측정값이 모이면 히트맵이 나와요'

    def _refresh_canvas(self):
        rec = self.records.get(self.view_item)
        c = self.canvas
        c.rec = rec
        c.live = self.view_item == self.live_item
        c.now = self._pressing(rec)
        if self.view == 1:
            values = heat_values(rec['points'], self.kind) if rec else {}
            c.placeholder = self._heat_placeholder(rec)
            c.heat = (values, self.kind)
            if self.dim and self.heat3d is not None:
                # 3D는 121점을 다 잰 뒤에만 만듭니다 (무거워서 점마다 다시 만들지 않음)
                n = len(rec['points']) if rec else 0
                done = rec is not None and (rec['result'] is not None or n >= len(DENSE_GRID))
                wait = (f'121점을 다 재면 3D가 나와요 (지금 {n} / {len(DENSE_GRID)}점)\n'
                        '2D 히트맵은 재는 동안에도 볼 수 있어요')
                self.heat3d.set_data(values if done and values else None, self.kind, c.selected,
                                     wait if not done else c.placeholder)
        c.refresh()

    def _refresh_side(self):
        """현재 점 · 점 상세 탭의 글 (둘이 같은 글 자리를 씀). 다른 탭이면 쓰지 않습니다."""
        if self.side_tab == TAB_NOW:
            self._fit_side(''.join(self._now_rows()))
        elif self.side_tab == TAB_DETAIL:
            self._fit_side(''.join(self._detail_rows()))
        if self.side_tab in (TAB_NOW, TAB_DETAIL):
            self._refresh_chart()

    @staticmethod
    def _curve(e):
        """점의 깊이-힘 곡선 (resample, 한 번만 셈). 없으면 None."""
        if e is None or not e.get('trace'):
            return None
        if '_curve' not in e:
            e['_curve'] = resample(e['trace'])
        return e['_curve']

    def _sheet_pcts(self, rec):
        """이 시트 점들의 곡선 % (점이 늘 때만 다시 셈)."""
        n = len(rec['points'])
        if rec.get('_pcts', (None,))[0] != n:
            curves = {k: self._curve(e) for k, e in rec['points'].items()}
            rec['_pcts'] = (n, sheet_pcts(curves, is_edge))
        return rec['_pcts'][1]

    def _refresh_chart(self):
        """그래프 2개: 현재 점 탭은 지금 누르는 점(실시간), 점 상세는 고른 칸."""
        title, cur, group, note, pct, rows = self._chart_spec(self.side_tab == TAB_NOW)
        self.chart.set_data(title, cur, group, note, pct)
        self.pair_chart.set_data('② 기공 판정 · 붙은 이웃과 함께 무른가', rows)

    def _chart_spec(self, now):
        """
        그래프 2개의 값: (제목, 이 점 곡선, 같은 묶음 곡선들, 안내, 곡선 %, ② 줄).

        now = 현재 점 탭 (지금 누르는 점, 실시간). 웹 화면은 늘 now로 같은 값을 그립니다.
        """
        live = None
        if now:
            rec = self.records.get(self.live_item)
            cell = self._pressing(rec)
            lv = self._live_now()
            if cell is not None:
                title = f'지금 누르는 점 {DENSE_ORDER[cell] + 1}번 · 실시간'
                live = resample(lv['trace']) if lv and lv.get('trace') else None
                cur = live
                note = '' if cur else '접촉하면 곡선이 그려져요'
            else:
                m = self.current_msg
                cell = m['cell'] if m and rec and m['item_id'] == rec['item'] else None
                title = f"방금 잰 점 {m['number']}번" if cell is not None else '기준 비교'
                cur = self._curve(rec['points'].get(cell)) if cell is not None else None
                note = '' if cell is not None else '측정(4단계)에서 실시간으로 그려져요'
        else:
            rec = self.records.get(self.view_item)
            cell = self.canvas.selected
            e = rec['points'].get(cell) if rec and cell is not None else None
            cur = self._curve(e)
            if cell is None:
                title, note = '기준 비교', '시트에서 칸을 누르면 그 점을 기준과 견줘요'
            else:
                title = f'{DENSE_ORDER[cell] + 1}번 점 ({cell[0] + 1}행 {cell[1] + 1}열)'
                note = '' if e else '아직 안 잰 점이에요'
        group, pcts, pct = [], {}, math.nan
        if rec and cell is not None:
            group = [self._curve(e) for k, e in rec['points'].items()
                     if k != cell and is_edge(k) == is_edge(cell)]
            group = [g for g in group if g]
            pcts = self._sheet_pcts(rec)
            if live:
                pct = curve_pct(live, group + [live])
            else:
                pct = pcts.get(cell, math.nan)
        rows = pair_rows(cell, pct, pcts, lambda k: DENSE_ORDER[k] + 1)
        return title, cur, group, note, pct, rows

    def _web_chart(self):
        """
        웹 그래프 2개: HMI 현재 점 탭과 같은 값 (지금 누르는 점은 실시간).

        cur · ref · void = GRID_MM(0~16 mm, 0.5 mm) 위 힘 N (없는 칸 None). ref는 이 점의 5 mm 힘에
        맞춘 같은 묶음 중앙값, void는 기공 선. rows = [이름, 평균 %, 약한 쪽 %].
        """
        title, cur, group, note, pct, rows = self._chart_spec(True)
        curves = [g for g in group if g]
        ref = aligned_ref(cur, median_curve(curves)) if len(curves) >= 3 else None

        def nums(curve):
            return None if not curve else [None if v is None else round(v, 2) for v in curve]
        return {'title': title, 'note': note, 'cur': nums(cur), 'ref': nums(ref),
                'void': nums(void_line(ref)), 'pct': round(pct, 1) if math.isfinite(pct) else None,
                'has_group': len(curves) >= 3,
                'rows': [[n, round(a, 1), round(w, 1)] for n, a, w in rows]}

    def _sheet_head(self, rec):
        now = rec['item'] == self.live_item and not rec['done']
        return (f'<p style="color:{MUTED};font-size:15px">시트 #{rec["item"]}'
                f'{" (지금 작업 중)" if now else ""} · {len(rec["points"])} / '
                f'{len(DENSE_GRID)}점</p>')

    @staticmethod
    def _cell_items(cell):
        r, c = cell
        x, y = to_robot(*CELL_AT[cell])
        return [('위치', f'{r + 1}행 {c + 1}열 · {"테두리" if is_edge(cell) else "안쪽"}'),
                ('좌표', f'({x:.0f}, {y:.0f}) mm')]

    def _now_rows(self):
        """현재 점 탭: 작업 중인 시트의 지금 누르는 점 (실시간)과 방금 잰 점. 고른 칸과 상관없음."""
        rec = self.records.get(self.live_item)
        if rec is None:
            return [f'<p style="color:{MUTED}">작업을 시작하면 지금 누르는 점이 여기에 나와요</p>']
        rows = [self._sheet_head(rec)]
        cell = self._pressing(rec)
        if cell is not None:
            rows.append(f'<p style="font-size:18px"><b>지금 누르는 점 {DENSE_ORDER[cell] + 1}번</b> '
                        f'<span style="color:{MUTED};font-size:14px">/ {len(DENSE_GRID)} · 누른 순서'
                        f'</span> <span style="color:{P_NOW_LINE};font-size:14px">● 실시간'
                        '</span></p>')
            rows.append(self._table(self._cell_items(cell) + self._live_items()))
        else:
            step = self.cell['step'] if self.cell['item_id'] == rec['item'] else 0
            if rec['result']:
                why = f"측정이 끝났어요 · {GRADE_TEXT[rec['result']['grade']]}"
            elif rec['done']:
                why = '이 시트는 끝났어요'
            elif 0 < step < 4:
                why = f'측정(4단계)이 시작되면 나와요 · 지금 {step}단계'
            else:
                why = '지금 누르는 점이 없어요 (측정 4단계에서 나와요)'
            rows.append(f'<p style="font-size:17px;color:{MUTED}">{why}</p>')
        m = self.current_msg
        if self.current_pos is not None and m and m['item_id'] == rec['item']:
            rows.append(f'<p style="font-size:18px;margin-top:12px"><b>방금 잰 점</b> '
                        f'<span style="color:{P_DONE}">■</span></p>')
            depth = (f"{m['depth_mm']:.1f} mm" if m['ok']
                     else f'<span style="color:{VIOLET}">측정 실패</span>')
            rows.append(self._table([('번호', f"{m['number']}번 / {len(DENSE_GRID)}"),
                                     ('좌표', f"({m['x_mm']:.0f}, {m['y_mm']:.0f})"),
                                     ('최대 힘', f"{m['force_n']:.1f} N"), ('누른 깊이', depth)]))
        if self.view_item != self.live_item:
            rows.append(f'<p style="color:{MUTED};font-size:14px;margin-top:12px">'
                        f'화면은 지난 시트 #{self.view_item}을 보는 중이에요</p>')
        return rows

    def _detail_rows(self):
        """점 상세 탭: 시트에서 고른 칸의 측정값과 판정 이유, 색 설명."""
        rows = []
        rec = self.records.get(self.view_item)
        cell = self.canvas.selected
        if rec:
            rows.append(self._sheet_head(rec))
        if cell not in CELL_AT:
            rows.append(f'<p style="color:{MUTED}">시트의 칸을 누르면 상세가 여기에 나와요</p>')
        else:
            m = rec['points'].get(cell) if rec else None
            pressing = cell == self._pressing(rec)
            mark = (f' <span style="color:{P_NOW_LINE};font-size:14px">● 지금 누르는 점</span>'
                    if pressing else '')
            rows.append(f'<p style="font-size:18px"><b>선택한 점 {DENSE_ORDER[cell] + 1}번</b> '
                        f'<span style="color:{MUTED};font-size:14px">/ {len(DENSE_GRID)} · 누른 순서'
                        f'</span>{mark}</p>')
            items = self._cell_items(cell)
            if m and m['ok']:
                s = stiffness_pct(rec['points']).get(cell)
                items += [('최대 힘', f"{m['force_n']:.1f} N"),
                          ('누른 깊이', f"{m['depth_mm']:.1f} mm"),
                          ('두께', thick_text(m['contact_z_mm'], ' mm')),
                          ('강성', '-' if s is None else
                           f'{signed(s, 0)}% <span style="color:{MUTED}">(묶음 중앙값 대비)</span>')]
            elif m:
                items.append(('측정', f'<span style="color:{VIOLET}">실패 (접촉 없음 또는 힘 상한 초과)</span>'))
            elif pressing:
                items += self._live_items()
            else:
                items.append(('측정', '아직 안 함'))
            rows.append(self._table(items))
            why = point_reasons(rec, cell)
            if why:
                rows.append(reason_html(why))           # 기공 칸이면 왜 재작업 · 불합격 대상인지

        def sq(color, text):
            return f'<span style="color:{color}">■</span> {text}'

        rows.append(f'<p style="color:{MUTED};font-size:15px;margin-top:14px">'
                    f'{sq(P_OK, "정상")} &nbsp;{sq(P_REWORK, "재작업 기공")} &nbsp;'
                    f'{sq(P_FAIL, "불합격 기공")}<br>'
                    f'{sq(P_NOW, "지금 누르는 칸")} &nbsp;{sq(P_DONE, "측정 완료")} &nbsp;'
                    f'{sq(P_TODO, "아직")} &nbsp;{sq(P_MISS, "측정 실패")}<br>'
                    '굵은 테두리 = 판정한 기공 묶음 · 보라 기호 = 펜으로 그릴 표시<br>'
                    '강성 % = 최대 힘 ÷ 누른 깊이, 테두리 · 안쪽 묶음 중앙값 대비 (+ 단단 · - 무름)</p>')
        return rows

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
        tab = self.tab_buttons[TAB_ALARM]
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
        """점 측정 표 (121줄). 창이 열려 있을 때만 채웁니다."""
        if not self.points.isVisible():
            return
        rec = self.records.get(self.view_item)
        self.points_title.setText(f'점 측정 · 시트 #{rec["item"]}' if rec else '점 측정')
        points = rec['points'] if rec else {}
        stiff = stiffness_pct(points)
        voids = void_cells(rec['result']) if rec and rec['result'] else set()
        for row, (r, c, sx, sy) in enumerate(DENSE_GRID):
            m = points.get((r, c))
            x, y = to_robot(sx, sy)
            values = [str(row + 1), f'{r + 1}-{c + 1}', f'({x:g}, {y:g})',
                      '테두리' if is_edge((r, c)) else '안쪽']
            if m and m['ok']:
                values += [f"{m['force_n']:.1f}", f"{m['depth_mm']:.1f}",
                           thick_text(m['contact_z_mm'])]
            elif m:
                values += [f"{m['force_n']:.1f}", '실패', '실패']
            else:
                values += ['-', '-', '-']
            s = stiff.get((r, c))
            values.append('-' if s is None else signed(s, 0))
            for col, text in enumerate(values):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignCenter)
                if (r, c) in voids:
                    item.setForeground(QColor(RED))
                elif m and not m['ok'] and col >= 4:
                    item.setForeground(QColor(VIOLET))
                elif not m and col >= 4:
                    item.setForeground(QColor(MUTED))
                self.table.setItem(row, col, item)
        if rec:
            self.points_note.setText(f'121점 중 {len(points)}점 측정 · 번호 = 누른 순서 · '
                                     '빨강 = 판정한 기공 칸 · 좌표는 로봇 베이스 mm · '
                                     '줄을 누르면 시트에서 그 칸을 표시해요')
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
        for k, name, bar, value in self.time_rows:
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

        self.robot_extra.setText(f'<span style="color:{MUTED}">그리퍼 폭</span> {self._grip_html()}')

    def _grip_html(self):
        """그리퍼 폭과 상태 (/onrobot_joint_states, 움직이는 동안 effort ≠ 0)."""
        g = self.grip_msg
        if g is None or not g.get('position') or not math.isfinite(g['position'][0]):
            return f'<b>-</b> <span style="color:{MUTED}">(값 없음)</span>'
        busy = any(abs(e) > 1e-6 for e in g.get('effort') or [])
        stale = time.monotonic() - self.grip_rx > JOINT_STALE_S
        state = '마지막 값' if stale else ('움직이는 중' if busy else '멈춤')
        w = grip_width_mm(g['position'][0])
        shut = ' (다 닫힘)' if w <= 1.0 else ''
        return (f'<b>{w:.0f} mm{shut}</b> '
                f'<span style="color:{MUTED}">· {state}</span>')

    @staticmethod
    def _table(items):
        cells = ''.join(f'<tr><td style="color:{MUTED};padding:3px 14px 3px 0">{k}</td>'
                        f'<td style="padding:3px 0"><b>{v}</b></td></tr>' for k, v in items)
        return f'<table style="font-size:16px">{cells}</table>'
