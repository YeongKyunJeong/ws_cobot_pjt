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
    assert status == 200 and json.loads(body) == {'logged_in': False, 'fresh': False}
    assert headers['Cache-Control'] == 'no-store'
    state.set_login(True)
    assert json.loads(get(base + '/api/state')[2])['logged_in'] is True
    state.set_login(False)
    assert json.loads(get(base + '/api/state')[2])['logged_in'] is False


def test_state_carries_main_values(server):
    state, base = server
    state.set_data(queue=[{'no': 1, 'status': 'running'}], robot={'speed_mm_s': 12.5})
    state.set_login(True)
    got = json.loads(get(base + '/api/state')[2])
    assert got['queue'][0]['status'] == 'running' and got['robot']['speed_mm_s'] == 12.5
    assert got['logged_in'] is True and got['fresh'] is True


def test_old_values_are_not_sent(server, monkeypatch):
    state, base = server
    state.set_data(queue=[{'no': 1, 'status': 'running'}])
    from seat_ui.web import state as module
    monkeypatch.setattr(module, 'ACTIVE_S', 0.0)        # 값이 오래됨 (아무도 안 보는 사이)
    got = json.loads(get(base + '/api/state')[2])
    assert got['fresh'] is False and 'queue' not in got


def test_page_has_both_screens(server):
    _state, base = server
    status, _headers, body = get(base + '/')
    assert status == 200
    assert 'HMI 로그인이 필요합니다' in body and '안녕하세요' in body
    assert '대기열' in body and '관절 각도 · 토크' in body and '그리퍼가 누르는 힘' in body
    assert '측정 맵 (121점)' in body and '그래프 자리' in body and '힘-깊이 곡선' not in body


def test_active_only_while_the_page_reads(server):
    state, base = server
    assert not state.active()                   # 아무도 안 읽음: HMI가 웹 값을 만들지 않음
    get(base + '/api/state')
    assert state.active()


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
