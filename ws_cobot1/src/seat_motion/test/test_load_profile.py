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
