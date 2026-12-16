from seat_motion.gripper import virtual_command, width_command


def test_gripper_commands():
    assert width_command(80) == '800'
    assert width_command(200) == '1100'
    assert width_command(-5) == '0'
    assert abs(float(virtual_command(110)) - -0.558505) < 1e-6
    assert abs(float(virtual_command(0)) - 0.785398) < 1e-6


def test_joint_to_width():
    from seat_motion.gripper import joint_to_width_mm, VIRTUAL_CLOSED_RAD, VIRTUAL_OPEN_RAD
    assert 105 < joint_to_width_mm(VIRTUAL_OPEN_RAD) < 115      # fully open
    assert 0 < joint_to_width_mm(VIRTUAL_CLOSED_RAD) < 10       # closed
