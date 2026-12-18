"""
작업자용 웹 서버 (Flask, 읽기 전용).

- ``GET /``: 화면 (static/index.html). 로그인 전이면 "HMI 로그인이 필요합니다", 로그인하면 메인 화면.
- ``GET /api/state``: ``{"logged_in": true | false, ...메인 화면 값}``. 화면이 0.25초마다 읽습니다.
- ``GET /static/<파일>``: 로봇 시뮬레이션 (robot3d.js, robot_model.json · .bin). 정해 둔 파일만.

HMI 창이 멈추지 않게 별도 스레드에서 돌고, 0.0.0.0에 열어 다른 PC에서도 접속할 수 있습니다.
조작 명령(시작 · 정지 등)은 두지 않습니다.
"""

import logging
from pathlib import Path
import threading

from flask import Flask, jsonify, send_from_directory
from werkzeug.serving import make_server

STATIC = Path(__file__).resolve().parent / 'static'
ASSETS = ('robot3d.js', 'robot_model.json', 'robot_model.bin')   # /static/ 으로 내보내는 파일
DEFAULT_PORT = 8080


def create_app(state):
    """state(WebState)를 읽어 내보내는 Flask 앱."""
    app = Flask(__name__, static_folder=None)

    @app.get('/')
    def index():
        return send_from_directory(STATIC, 'index.html')

    @app.get('/static/<name>')
    def asset(name):
        if name not in ASSETS:
            return 'not found', 404
        resp = send_from_directory(STATIC, name)
        resp.headers['Cache-Control'] = 'no-cache'      # 바뀌었을 때만 다시 받음 (약 0.5 MB)
        return resp

    @app.get('/api/state')
    def api_state():
        return jsonify(state.snapshot())

    @app.after_request
    def no_cache(resp):
        resp.headers.setdefault('Cache-Control', 'no-store')     # 늘 지금 상태를 보여 줌
        return resp

    return app


class WebServer:
    """웹 서버 스레드. start()가 실패해도(포트 사용 중 등) HMI는 계속 돕니다."""

    def __init__(self, state, host='0.0.0.0', port=DEFAULT_PORT):
        self.state, self.host, self.port = state, host, int(port)
        self._server = None
        self._thread = None

    def start(self):
        """서버를 띄우고 실제 포트를 돌려줍니다 (port=0이면 빈 포트). 실패하면 OSError."""
        logging.getLogger('werkzeug').setLevel(logging.WARNING)   # 0.25초마다의 요청 기록은 끔
        try:
            self._server = make_server(self.host, self.port, create_app(self.state),
                                       threaded=True)
        except SystemExit:      # werkzeug는 포트가 쓰이고 있으면 sys.exit(1)을 부름: HMI까지 꺼지면 안 됨
            raise OSError(f'포트 {self.port}를 다른 프로그램이 쓰고 있습니다') from None
        self.port = self._server.server_port
        self._thread = threading.Thread(target=self._server.serve_forever, name='seat_web',
                                        daemon=True)
        self._thread.start()
        return self.port

    def stop(self):
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
