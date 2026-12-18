"""작업자용 웹 서버: 로그인 전 · 후 응답, 화면 파일, 읽기 전용."""

import json
import time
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
    got = json.loads(body)
    assert abs(got.pop('now') - time.time()) < 5        # HMI 시계 (웹 머리줄 시각 · 재생)
    assert status == 200 and got == {'logged_in': False, 'fresh': False}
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
    assert got['fresh'] is False and 'queue' not in got and 'track' not in got


def test_track_sends_recent_robot_samples(server):
    """로봇 자세 기록: 최근 TRACK_S 안의 것만, 값이 오래되면 안 보냄."""
    state, base = server
    now = time.time()
    state.push_sample([now - 5.0, 0, 0, 0, 0, 0, 0, None, 4, 0])     # 오래됨
    for k in range(3):
        state.push_sample([now - 0.3 + 0.1 * k, 0.1 * k, 0, 1.57, 0, 1.57, 3.14, 0.5, 4, 0])
    state.set_data(queue=[])
    got = json.loads(get(base + '/api/state')[2])
    assert [round(s[1], 1) for s in got['track']] == [0.0, 0.1, 0.2]
    assert got['track'][0][7:] == [0.5, 4, 0]


def test_page_has_both_screens(server):
    _state, base = server
    status, _headers, body = get(base + '/')
    assert status == 200
    assert 'HMI 로그인이 필요합니다' in body and 'id="stateText"' not in body   # 현재 상태는 뺌
    assert 'id="clock"' in body and 'id="ping"' in body and 'id="workTime"' in body   # 머리줄
    assert '대기열' in body and '관절 각도 · 토크' in body and '그리퍼가 누르는 힘' in body
    assert '그래프 자리' in body and '힘-깊이 곡선' not in body
    assert '안녕하세요' not in body and '측정 맵' not in body and 'cMap' not in body   # 지운 창


def test_robot_simulation_files(server):
    """로봇 시뮬레이션: 페이지에 자리, 정해 둔 파일만 내보냄, 모델 JSON과 메시가 맞음."""
    _state, base = server
    body = get(base + '/')[2]
    assert '로봇 시뮬레이션' in body and 'id="cRobot"' in body and '/static/robot3d.js' in body
    assert 'robot3d.cell(cell)' in body and '책상' in body and '펜 자국' in body   # 셀 장면 · 범례
    assert 'robot3d.feed(s.track, s.now)' in body and 'id="simState"' in body      # 재생 · 상태 표
    status, headers, js = get(base + '/static/robot3d.js')
    assert status == 200 and 'class View' in js and headers['Cache-Control'] == 'no-cache'
    model = json.loads(get(base + '/static/robot_model.json')[2])
    with urllib.request.urlopen(base + '/static/robot_model.bin', timeout=3) as r:
        blob = r.read()
    names = {j['name'] for j in model['joints']}
    assert {f'joint_{k}' for k in range(1, 7)} | {'rg2_finger_joint'} <= names
    assert model['root'] in ('world', 'base_link')      # URDF는 world → base_link 고정
    for m in model['meshes']:                   # 메시가 파일 안에 있음
        size = 4 if m['u32'] else 2
        assert m['v_off'] + m['v_n'] * 6 <= m['f_off']
        assert m['f_off'] + m['f_n'] * 3 * size <= len(blob)
    used = {s['mesh'] for shapes in model['links'].values() for s in shapes}
    assert used == set(range(len(model['meshes'])))
    for bad in ('/static/index.html', '/static/../state.py', '/static/x.js'):
        with pytest.raises(urllib.error.HTTPError) as err:
            urllib.request.urlopen(base + bad, timeout=3)
        assert err.value.code == 404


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
