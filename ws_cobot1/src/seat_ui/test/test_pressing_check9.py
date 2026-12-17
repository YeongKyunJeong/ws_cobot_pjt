from types import SimpleNamespace

import pytest

main_page = pytest.importorskip('seat_ui.main_page')


def page(detail, step=5, item=3):
    p = SimpleNamespace(cell={'step': step, 'item_id': item, 'detail': detail}, view_item=3)
    p.CHECK9_NOW = main_page.MainPage.CHECK9_NOW
    return p


def rec(*xy):
    return {'extras': [{'zone': 15, 'x_mm': x, 'y_mm': y, 'label': f'15-{i}'}
                       for i, (x, y) in enumerate(xy, 1)]}


def now(p, r):
    return main_page.MainPage._pressing_check9(p, r)


def test_next_check9_point_is_the_one_being_pressed():
    r = rec((485, -25.5), (515, -25.5), (545, -25.5))
    assert now(page('CHECK9 #15 누르는 중 (485.0, -1.5)'), r) == (485.0, -1.5, '15-4')


def test_pressing_a_point_again_keeps_its_label():
    r = rec((485, -25.5), (515, -25.5))
    assert now(page('CHECK9 #15 누르는 중 (515.0, -25.5)'), r) == (515.0, -25.5, '15-2')


def test_nothing_outside_check9_or_after_the_point():
    r = rec((485, -25.5))
    assert now(page('CHECK9 #15 (485,-25.5)'), r) is None
    assert now(page('CHECK9 #15 누르는 중 (485.0, -1.5)', step=4), r) is None
    assert now(page('CHECK9 #15 누르는 중 (485.0, -1.5)', item=4), r) is None
