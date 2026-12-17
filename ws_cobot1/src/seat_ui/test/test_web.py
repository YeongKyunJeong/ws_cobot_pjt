"""작업자용 웹 서버: 로그인 전 · 후 응답, 화면 파일, 읽기 전용."""

import json
import urllib.error
import urllib.request

import pytest

pytest.importorskip('flask')

from seat_ui.web.server import WebServer  # noqa: E402
from seat_ui.web.state import WebState  # noqa: E402


@pytest.fixture
def server():
    state = WebState()
    web = WebServer(state, host='127.0.0.1', port=0)
    port = web.start()
    yield state, f'http://127.0.0.1:{port}'
    web.stop()


def get(url):
    with urllib.request.urlopen(url, timeout=3) as r:
        return r.status, r.headers, r.read().decode()


def test_state_follows_login(server):
    state, base = server
    status, headers, body = get(base + '/api/state')
    assert status == 200 and json.loads(body) == {'logged_in': False}
    assert headers['Cache-Control'] == 'no-store'
    state.set_login(True)
    assert json.loads(get(base + '/api/state')[2]) == {'logged_in': True}
    state.set_login(False)
    assert json.loads(get(base + '/api/state')[2]) == {'logged_in': False}


def test_page_has_both_screens(server):
    _state, base = server
    status, _headers, body = get(base + '/')
    assert status == 200
    assert 'HMI 로그인이 필요합니다' in body and '안녕하세요' in body


def test_read_only(server):
    _state, base = server
    req = urllib.request.Request(base + '/api/state', data=b'{}', method='POST')
    with pytest.raises(urllib.error.HTTPError) as err:
        urllib.request.urlopen(req, timeout=3)
    assert err.value.code == 405


def test_port_in_use():
    first = WebServer(WebState(), host='127.0.0.1', port=0)
    port = first.start()
    try:
        with pytest.raises(OSError):
            WebServer(WebState(), host='127.0.0.1', port=port).start()
    finally:
        first.stop()
