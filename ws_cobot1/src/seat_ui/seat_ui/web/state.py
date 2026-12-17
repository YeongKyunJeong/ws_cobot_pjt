"""HMI에서 웹 화면으로 내보내는 상태. Qt 스레드가 쓰고 웹 서버 스레드가 읽습니다."""

import threading


class WebState:
    """지금은 HMI 로그인 여부만. 화면에 보일 값이 늘면 여기에 더합니다."""

    def __init__(self):
        self._lock = threading.Lock()
        self._logged_in = False

    def set_login(self, logged_in):
        with self._lock:
            self._logged_in = bool(logged_in)

    def snapshot(self):
        """웹 서버가 JSON으로 내보낼 값 (사본)."""
        with self._lock:
            return {'logged_in': self._logged_in}
