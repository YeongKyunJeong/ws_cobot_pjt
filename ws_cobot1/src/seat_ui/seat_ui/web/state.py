"""HMI에서 웹 화면으로 내보내는 상태. Qt 스레드가 쓰고 웹 서버 스레드가 읽습니다."""

import copy
import threading
import time

ACTIVE_S = 3.0      # 이 시간 안에 웹 화면이 읽어 갔으면 접속 중으로 봄


class WebState:
    """로그인 여부와 메인 화면 값(대기열 · 측정 맵 · 로봇 값). 화면에 보일 값이 늘면 여기에 더합니다."""

    def __init__(self):
        self._lock = threading.Lock()
        self._logged_in = False
        self._data = {}
        self._data_t = None         # 메인 화면 값을 마지막으로 바꾼 시각 (monotonic)
        self._read_t = None         # 웹 화면이 마지막으로 읽어 간 시각 (monotonic)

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

    def snapshot(self):
        """
        웹 서버가 JSON으로 내보낼 값 (사본). 읽어 간 시각을 기억합니다 (active).

        아무도 안 보는 동안 HMI는 값을 만들지 않으므로, 오래된 값(ACTIVE_S 넘음)은 내보내지 않고
        fresh = false만 줍니다. 화면을 처음 열면 다음 읽기(0.5초 뒤)부터 지금 값이 옵니다.
        """
        now = time.monotonic()
        with self._lock:
            self._read_t = now
            fresh = self._data_t is not None and now - self._data_t < ACTIVE_S
            out = copy.deepcopy(self._data) if fresh else {}
            out['logged_in'] = self._logged_in
            out['fresh'] = fresh
            return out
