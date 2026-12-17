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


def test_check9_found_colours_suspects_then_results():
    r = {'check9': {}}
    found = main_page.MainPage._check9_found
    p = page('')
    p.CHECK9_FOUND = main_page.MainPage.CHECK9_FOUND
    found(p, r, 'CHECK9 시작 · 의심 9, 15, 22')
    assert r['check9'] == {9: '의심', 15: '의심', 22: '의심'}
    found(p, r, 'CHECK9 #15 누르는 중 (365.0, 22.5) · 의심 9, 15, 22 · 이상 15 · 정상 22')
    assert r['check9'] == {9: '의심', 15: '이상', 22: '정상'}
    found(p, r, 'CHECK9 #9 작은 기공 · 의심 9, 15, 22 · 이상 15 · 작은 기공 9 · 정상 22')
    assert r['check9'] == {9: '작은 기공', 15: '이상', 22: '정상'}
