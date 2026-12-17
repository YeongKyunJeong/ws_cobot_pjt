# /rt_topic/seat_probe (Doosan driver patch)

inspect_server reads `[time_stamp s, BASE TCP z mm, TCP Fz N]` from `/rt_topic/seat_probe`
every 10 ms. The Doosan driver (`ws_dsr/src`, submodule ahnisinc/cobot_rg2) does not
publish it, so without this patch every inspection fails ("No fresh RT data") and the
sheet goes to the manual slot.

The patch publishes it from `dsr_hardware2` `read()`, the 100 Hz control loop, every cycle,
stamped with the PC clock: the controller's RT `time_stamp` froze for up to ~1 s during
probing while the joints kept updating, and inspect_server drops frames whose stamp did not
advance. Publishing
from the `dsr_controller2` plugin (timer or own thread) paused up to ~1 s on the robot
while motion services ran; the control loop did not (joint_states stayed smooth).

The same patch fills `effort` in `/dsr01/joint_states` with the controller's estimated joint
torque (RT `actual_joint_torque`, Nm), so the run bags record it (it was NaN: the M0609
ros2_control xacro had no effort state interface and `dsr_hardware2` skipped it). Effort
control stays unsupported.

```bash
cd ~/ws_cobot_pjt/ws_cobot_pjt/ws_dsr/src
git checkout -- doosan-robot2    # only if an older version of this patch is applied
git apply ../../ws_cobot1/tools/dsr_seat_probe.patch
cd .. && colcon build --packages-select dsr_hardware2 dsr_description2
```

Then restart the driver (`sodreal`) and check: `ros2 topic hz /rt_topic/seat_probe` (~100 Hz,
also while the robot moves).
`ros2 topic echo --once /dsr01/joint_states` shows numbers in `effort`, not NaN.
