import struct
from unittest.mock import Mock

import pytest

from seat_motion.motion_server_VR19 import RG2


def status(raw, corrected, flags=0):
    rg = RG2(None, 65)
    frame = [0] * 18
    frame[0], frame[9], frame[10], frame[17] = 70, raw, flags, corrected
    rg.exchange = Mock(return_value=struct.pack('>BB18h', 3, 36, *frame))
    result = rg.status()
    rg.exchange.assert_called_once_with(struct.pack('>BHH', 3, 258, 18))
    return result


def test_offset_closure():
    assert status(115, -24) == (0, 0.)
    assert status(115, -24, 1) == (1, 0.)
    assert status(1100, 960) == (0, 96.)


@pytest.mark.parametrize('args', [(115, -24, 4), (900, -24), (109, -31), (115, 1121)])
def test_reject_bad_readings(args):
    with pytest.raises(RuntimeError):
        status(*args)
