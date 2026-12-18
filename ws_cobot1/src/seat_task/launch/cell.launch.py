"""
Start the whole cell except the robot drivers (run sodvir or sodreal first).

    ros2 launch seat_task cell.launch.py mode:=real              # real robot + RG2
    ros2 launch seat_task cell.launch.py mode:=virtual ui:=false # emulator, no HMI
    ws_cobot1/tools/cell_run.sh real                             # same, with run records

Nodes and what they serve:
    task_manager    /cell/* services, /cell/state, /inspection/judged, /inspection/result
    motion_server   /motion/load, /motion/unload (real only), /motion/home
    mark_server     /motion/mark
    inspect_server  /inspection/inspect (+ /inspection/point while measuring)
    ui_bridge       PyQt HMI (ui:=true)
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


# Generous limits for the integrated cell (seat_scan.yaml values in brackets).
# Force limits and grading thresholds are left as they are.
LOOSE = {
    'probe_rt_timeout_s': 1.0,       # [0.2] RT stream gap; the driver paused ~0.25 s
    # probe_rt_queue_size stays 100 (1 s): a longer queue only turns a slow
    # reader into 'stale RT data' (seen on the robot with 500).
    'service_timeout_s': 5.0,        # [2.0]
    'motion_timeout_s': 60.0,        # [30.0]
    'grip_settle_timeout_s': 5.0,    # [2.0]
    'grip_feedback_wait_s': 3.0,     # [1.0]
}


# The scan JSON (11-45 MB a sheet) is saved under scans/; printing it as well
# filled cell.log with over a million lines and held inspect_server for seconds.
QUIET = {'print_result': False}

# CHECK9 ring NORMAL: press the suspect once more, the same suspect metric again
# = a void smaller than the ring. Off: 12-17 18:01 a NORMAL sheet had #9 as a
# suspect too and this rule made it a small void, so the sheet failed (#9 stands
# out on any sheet: its place, not a void).
SMALL_VOID = {'check9_center_repeat': False}

# Faster inspection moves that leave the pressing stroke as measured
# (seat_scan.yaml values in brackets). The stroke speed is the probe_speed
# argument: the grading limits were set at 2.5 mm/s.
# Checked against the 2026-12-17 bags: at 100 mm/s, 65 mm/s^2 the scan peaked at
# 21 deg/s and 35 deg/s^2 (J3); x2 speed and x3 acceleration stay under the
# robot-tested fast Load / Unload peaks (58-80 deg/s, 93-169 deg/s^2).
FAST = {
    'travel_velocity_mm_s': 200.0,       # [100] between points, in the air
    'travel_acceleration_mm_s2': 200.0,  # [65]
    # Waits at each point, about 1.2 s a point. The force zero is the first
    # falling sample of the stroke, not the reading after this settle.
    'probe_start_delay_s': 0.5,          # [1.0] settle before the start Fz reading
    'compliance_transition_s': 0.3,      # [0.5] compliance on / off, twice a point
    # acceleration_mm_s2 (stroke start ramp) stays 10 as in seat_scan.yaml. The
    # 12-17 15:01 run with (20, 0.5, 0.3) matched no other run, but its #13 jump
    # came back at 16:21 with (10, 1.0, 0.5), and 8 mm/s showed that the stroke
    # shape (speed, ramp) moves the scores: so only the waits are shortened.
}


def inspect_server(context, scan):
    """inspect_server with seat_scan.yaml; scan_dir (if given) replaces output_dir."""
    folder = LaunchConfiguration('scan_dir').perform(context)
    return [Node(package='seat_inspection', executable='inspect_server', output='screen',
                 parameters=[scan, LOOSE, QUIET, FAST, SMALL_VOID,
                             {'probe_velocity_mm_s': ParameterValue(
                                 LaunchConfiguration('probe_speed'), value_type=float),
                              'scan_method': LaunchConfiguration('scan_method')}]
                 + ([{'output_dir': folder}] if folder else []))]


def generate_launch_description():
    mode = LaunchConfiguration('mode')
    real = PythonExpression(["'", mode, "' == 'real'"])
    virtual = PythonExpression(["'", mode, "' != 'real'"])
    scan = os.path.join(get_package_share_directory('seat_inspection'), 'config',
                        'seat_scan.yaml')
    ui = os.path.join(get_package_share_directory('seat_ui'), 'launch', 'ui_bridge.launch.py')
    return LaunchDescription([
        DeclareLaunchArgument('mode', default_value='real', description='real | virtual'),
        DeclareLaunchArgument('ui', default_value='true'),
        DeclareLaunchArgument('rg2_ip', default_value='192.168.1.1'),
        DeclareLaunchArgument('fast_motion', default_value='true',
                              description='faster Load and Unload speeds (motion_server, '
                                          'trial on the robot; false = previous speeds)'),
        # 4.0 on the 12-17 test sheet: same 30 mm void found, PRESS27 scores
        # matched the 2.5 mm/s runs (r 0.71), 14.7 s a point instead of 22.5,
        # peak force 25.4 N (limit 30). At 8.0 (12-17 16:08) the scores no
        # longer matched any slower run (r -0.02 to 0.20) and both voids were
        # missed, so back to 4.0, the fastest speed checked so far.
        DeclareLaunchArgument('probe_speed', default_value='4.0',
                              description='inspection stroke mm/s (grading limits set at 2.5)'),
        DeclareLaunchArgument('speed', default_value='100',
                              description='start speed % (task_manager)'),
        DeclareLaunchArgument('scan_method', default_value='dense',
                              description='press27 | dense (121 position-control presses)'),
        DeclareLaunchArgument('scan_dir', default_value='',
                              description='inspection scan folder (empty = seat_scan.yaml)'),
        Node(package='seat_task', executable='task_manager', output='screen',
             parameters=[{'require_weight_check': real, 'speed_pct': ParameterValue(LaunchConfiguration('speed'),
                                                      value_type=int)}]),
        Node(package='seat_motion', executable='motion_server', output='screen',
             parameters=[{'real': real, 'rg2_ip': LaunchConfiguration('rg2_ip'),
                          'fast_motion': ParameterValue(LaunchConfiguration('fast_motion'),
                                                        value_type=bool),
                          # Load leaves the RG2 closed; inspect presses with it closed.
                          'load_end_open': False}]),
        Node(package='seat_motion', executable='mark_server', output='screen',
             parameters=[{'virtual': virtual}]),
        OpaqueFunction(function=inspect_server, args=[scan]),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(ui),
                                 condition=IfCondition(LaunchConfiguration('ui'))),
    ])
