"""12-18: the halfway push that puts the sheet back +x."""

from seat_inspection import dense


class Driver:
    def __init__(self):
        self.moves = []

    def move(self, target, *, monitor, speed_limit=None):
        monitor()
        self.moves.append((list(target), speed_limit))


class Log:
    def info(self, _):
        pass


def test_reseat_pushes_from_outside_the_minus_x_edge_below_the_top():
    d = Driver()
    hover = [335.0, 22.5, 175.0, 47.85, 179.97, -132.18]
    info = dense.reseat(d, hover, {(0, 0): 163.0, (0, 1): 162.0, (1, 0): 164.0}, 185.0,
                        lambda: None, Log())
    xs = [m[0][0] for m in d.moves]
    zs = [m[0][2] for m in d.moves]
    face = dense.RESEAT_EDGE_X - dense.RESEAT_FINGER_MM
    assert xs[0] == xs[1] == face - dense.RESEAT_CLEAR_MM      # down outside the sheet
    assert zs[0] == 185.0 and zs[1] == 163.0 - dense.RESEAT_DOWN_MM
    assert xs[2] == face and d.moves[2][1] == dense.RESEAT_SPEED   # the push, slow
    assert xs[3] < face and zs[4] == 185.0                     # back off, then up
    assert all(m[0][1] == 22.5 and m[0][3:] == hover[3:] for m in d.moves)
    assert info['x_to'] == face
