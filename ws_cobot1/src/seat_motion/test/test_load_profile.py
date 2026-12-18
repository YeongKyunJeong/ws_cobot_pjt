"""Load transfer tuning must preserve slow approaches and UI scaling."""
from seat_motion import motion_server_VR19 as vr


def test_transfer_only():
    for offset in vr.PICK_OFFSETS_MM:
        changed = set()
        for label, _, speed in vr.plan(offset_mm=offset):
            if not speed:
                continue
            old = vr.load_limits(label, speed, 1., False)
            new = vr.load_limits(label, speed, 1., True)
            assert old[0] == speed
            assert vr.load_limits(label, speed, .5, True) == tuple(x / 2 for x in new)
            if new != old:
                changed.add(vr.TILT_PREFIX if label.startswith(vr.TILT_PREFIX) else label)
        assert changed == {
            '픽 상공', '수직 인양 (+Z 70 mm)', vr.TILT_PREFIX, vr.SHIFT_STEP,
            vr.CARRY, vr.GUIDE_HIGH, vr.UNWIND, vr.ALIGN_ENTRY,
            '1차 이탈', '2차 상공', '2차 이탈',
        }


def test_fast_load_covers_both_slots_and_scales():
    for offset in vr.PICK_OFFSETS_MM:
        keys = set()
        speeds = []
        for label, _, speed in vr.plan(offset_mm=offset):
            if not speed:
                continue
            if label.startswith(vr.TILT_PREFIX) and vr.TILT_PREFIX in keys:
                continue
            keys.add(vr.TILT_PREFIX if label.startswith(vr.TILT_PREFIX) else label)
            normal = vr.load_limits(label, speed, 1.)
            fast = vr.load_limits(label, speed, 1., fast=True)
            speeds.append(fast[0])
            assert all(a > b > 0 for a, b in zip(fast, normal))
            assert vr.load_limits(label, speed, .5, fast=True) == tuple(x / 2 for x in fast)
        assert keys == set(vr.FAST_LOAD)
        assert speeds == [               # 12-18 16:40: alignment air moves faster
            80, 80, 80, 120, 80, 200, 80, 80, 80, 80, 80, 80, 80,
            120, 80, 80, 200, 150, 120, 80, 80, 200]


def test_load_can_end_with_the_rg2_closed():
    from seat_motion import motion_server_VR19 as vr
    assert vr.plan()[-1][0] == '다음 작업 준비'
    closed = vr.plan(open_at_end=False)
    assert closed[-1][0] != '다음 작업 준비' and len(closed) == len(vr.plan()) - 1


def test_fast_motion_turns_faster_only_on_the_second_alignment_entry():
    from seat_motion.motion_server_VR19 import line_rotation
    assert line_rotation('2차 상공', 1.0, fast=True) == (60., 120.)
    assert line_rotation('2차 상공', 0.5, fast=False) == (5., 10.)
    assert line_rotation('2차 밀기', 1.0, fast=True) == (10., 20.)
