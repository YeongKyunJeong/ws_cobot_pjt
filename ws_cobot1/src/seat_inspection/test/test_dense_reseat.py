"""12-18: the halfway push that puts the sheet back +x, then +y, like the Load alignment."""

import pytest
from seat_inspection import dense


class Driver:
    def __init__(self):
        self.moves = []
        self.turns = []

    def move(self, target, *, monitor, speed_limit=None, travel=None, rotation=None):
        monitor()
        assert travel == dense.RESEAT_TRAVEL
        self.turns.append(rotation)
        self.moves.append((list(target), speed_limit))


class Log:
    def info(self, _):
        pass


def test_reseat_pushes_only_plus_x_like_the_load_alignment():
    d = Driver()
    hover = [335.0, 22.5, 175.0, 47.85, 179.97, -132.18]
    info = dense.reseat(d, hover, {(0, 0): 163.0}, 185.0, lambda: None, Log())
    x1, y = dense.RESEAT_TO
    poses = [m[0] for m in d.moves]
    assert all(p[1] == y for p in poses[:5])                     # the +x part: no y
    assert poses[0][2] == 185.0 and poses[0][3:] == list(dense.RESEAT_ABC)   # turned up high
    assert poses[1][:3] == [x1 - dense.RESEAT_RUN_MM, y, dense.RESEAT_Z]     # down outside
    assert poses[2][:3] == [x1, y, dense.RESEAT_Z]               # the push: +x only, slow
    assert d.moves[2][1] == dense.RESEAT_SPEED
    assert poses[3][0] == pytest.approx(x1 - 10.0)               # back 10 mm (-x)
    assert poses[4][2] == 185.0                                  # then up
    assert poses[-1][3:] == hover[3:]                            # scan orientation again
    assert info['x_to'] == x1 and info['z'] == dense.RESEAT_Z
    xy, y1 = dense.RESEAT_Y_TO                                    # then the quick +y push
    assert poses[5][:3] == [xy, y1 - dense.RESEAT_RUN_MM, 185.0]
    assert poses[5][3:] == list(dense.RESEAT_Y_ABC)
    assert poses[6][:3] == [xy, y1 - dense.RESEAT_RUN_MM, dense.RESEAT_Z]
    assert poses[7][:3] == [xy, y1, dense.RESEAT_Z] and d.moves[7][1] == dense.RESEAT_Y_SPEED
    assert poses[8][:3] == [xy, y1 - 10.0, dense.RESEAT_Z]       # back 10 mm (-y)
    assert poses[9] == [xy, y1 - 10.0, dense.RESEAT_Z + dense.RESEAT_Y_CLEAR_MM,
                        *dense.RESEAT_Y_ABC]                     # then straight up, no turn
    assert poses[10][2] == 185.0 and len(poses) == 11            # up, turning back on the way
    assert poses[10][:2] == [xy, y1 - 10.0] and poses[10][3:] == hover[3:]
    assert all(p[0] == xy for p in poses[5:])                    # the +y part: no x
    assert d.turns[-1][0] == dense.RESEAT_TURN_DEG_S             # the lift turns back slowly
    assert all(t == dense.RESEAT_TURN for t in d.turns[:-1])


def test_reseat_matches_motion_alignment_end():
    m = pytest.importorskip('seat_motion.motion_server_VR19')
    end = m.gripper_tcp(m.P['x1'])
    assert abs(end[0] - dense.RESEAT_TO[0]) < 0.3 and abs(end[1] - dense.RESEAT_TO[1]) < 0.3
    assert tuple(m.P['x1'][3:]) == dense.RESEAT_ABC and m.ALIGN_TCP_Z_MM == dense.RESEAT_Z
    end = m.gripper_tcp(m.P['y1'])
    assert abs(end[0] - dense.RESEAT_Y_TO[0]) < 0.3 and abs(end[1] - dense.RESEAT_Y_TO[1]) < 0.3
    assert tuple(m.P['y1'][3:]) == dense.RESEAT_Y_ABC


def test_reseat_three_times_on_the_minus_x_edge():
    assert dense.RESEAT_AFTER == ((3, 0), (5, 0), (7, 0))
    order = {(p['row'], p['col']): i + 1 for i, p in enumerate(dense.grid([335.0, -97.5]))}
    assert [order[k] for k in dense.RESEAT_AFTER] == [44, 66, 88]
