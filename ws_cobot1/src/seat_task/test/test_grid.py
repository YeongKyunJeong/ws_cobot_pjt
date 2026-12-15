from seat_task.grid import grid27, is_edge
from seat_task.steps import scan_step


def test_plan_grid():
    pts = grid27(300, 300, 30)
    assert len(pts) == 27
    assert pts[0] == (30, 30)
    assert pts[5] == (60, 78)
    assert pts[-1] == (240, 270)
    assert sorted({y for _, y in pts}) == [30, 78, 126, 174, 222, 270]


def test_edge_group_is_13():
    pts = grid27(300, 300, 30)
    assert sum(is_edge(i, pts) for i in range(27)) == 13


def test_scan_steps():
    assert [scan_step(k) for k in range(4)] == [4, 5, 5, 6]
