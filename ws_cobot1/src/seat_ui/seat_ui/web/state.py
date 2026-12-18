"""HMI에서 웹 화면으로 내보내는 상태. Qt 스레드가 쓰고 웹 서버 스레드가 읽습니다."""

from collections import deque
import copy
import threading
import time

ACTIVE_S = 3.0      # 이 시간 안에 웹 화면이 읽어 갔으면 접속 중으로 봄
TRACK_S = 2.0       # 로봇 자세 기록: 이만큼 지난 것까지 보냄 (화면이 0.25초마다 읽어 이어 붙임)
TRACK_MAX = 60      # 기록 칸 수 (10 Hz면 6초)


class WebState:
    """로그인 여부와 메인 화면 값(대기열 · 측정 맵 · 로봇 값). 화면에 보일 값이 늘면 여기에 더합니다."""

    def __init__(self):
        self._lock = threading.Lock()
        self._logged_in = False
        self._data = {}
        self._data_t = None         # 메인 화면 값을 마지막으로 바꾼 시각 (monotonic)
        self._read_t = None         # 웹 화면이 마지막으로 읽어 간 시각 (monotonic)
        self._track = deque(maxlen=TRACK_MAX)   # [시각 (epoch s), J1~J6 rad, 손가락 rad, 단계, 수동]

    def active(self):
        """웹 화면이 접속 중인가. 아무도 안 보면 HMI가 값을 만들지 않습니다 (실제 셀 부담 줄이기)."""
        with self._lock:
            return self._read_t is not None and time.monotonic() - self._read_t < ACTIVE_S

    def set_login(self, logged_in):
        with self._lock:
            self._logged_in = bool(logged_in)

    def set_data(self, **values):
        """메인 화면 값을 통째로 바꿉니다 (queue · map · robot · state_text 등)."""
        with self._lock:
            self._data = values
            self._data_t = time.monotonic()

    def push_sample(self, sample):
        """
        로봇 자세 하나 (joint_states가 올 때마다, 웹을 보는 동안만). sample[0] = 시각 (time.time()).

        웹 시뮬레이션은 이 기록을 조금 늦게 그대로 재생해, 0.25초 읽기 사이의 움직임(누르고 올라간 뒤
        옆으로 감)도 실제와 같게 그립니다.
        """
        with self._lock:
            self._track.append(list(sample))

    def snapshot(self):
        """
        웹 서버가 JSON으로 내보낼 값 (사본). 읽어 간 시각을 기억합니다 (active).

        아무도 안 보는 동안 HMI는 값을 만들지 않으므로, 오래된 값(ACTIVE_S 넘음)은 내보내지 않고
        fresh = false만 줍니다. 화면을 처음 열면 다음 읽기(0.25초 뒤)부터 지금 값이 옵니다.
        """
        now = time.monotonic()
        with self._lock:
            self._read_t = now
            fresh = self._data_t is not None and now - self._data_t < ACTIVE_S
            out = copy.deepcopy(self._data) if fresh else {}
            out['logged_in'] = self._logged_in
            out['fresh'] = fresh
            wall = time.time()
            out['now'] = wall           # 웹 화면 시계 · 재생 시각을 HMI 시계에 맞춤
            if fresh:
                out['track'] = [list(x) for x in self._track if x[0] > wall - TRACK_S]
            return out
