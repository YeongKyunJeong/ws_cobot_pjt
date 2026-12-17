# /rt_topic/seat_probe (Doosan driver patch)

inspect_server reads `[time_stamp s, BASE TCP z mm, TCP Fz N]` from `/rt_topic/seat_probe`
every 10 ms, published from its own thread (a node timer stalled ~250 ms
while a motion service ran). The Doosan driver (`ws_dsr/src`, submodule ahnisinc/cobot_rg2) does not
publish it, so without this patch every inspection fails after 3 s
("No fresh RT data") and the sheet goes to the manual slot.

```bash
cd ~/ws_cobot_pjt/ws_cobot_pjt/ws_dsr/src
git apply ../../ws_cobot1/tools/dsr_seat_probe.patch
cd .. && colcon build --packages-select dsr_controller2
```

Then restart the driver (`sodreal`) and check: `ros2 topic hz /rt_topic/seat_probe` (~100 Hz).
