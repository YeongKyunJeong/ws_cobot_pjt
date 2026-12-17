"""
Start the whole cell except the robot drivers (run sodvir or sodreal first).

    ros2 launch seat_task cell.launch.py mode:=real              # real robot + RG2
    ros2 launch seat_task cell.launch.py mode:=virtual ui:=false # emulator, no HMI
    ws_cobot1/tools/cell_run.sh real                             # same, with run records

Nodes and what they serve:
    task_manager    /cell/* services, /cell/state, /inspection/judged, /inspection/result
    motion_server   /motion/load, /motion/unload (real only), /motion/home
                    optimize_load:=true (default) uses the faster Load transfer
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


def inspect_server(context, scan):
    """inspect_server with seat_scan.yaml; scan_dir (if given) replaces output_dir."""
    folder = LaunchConfiguration('scan_dir').perform(context)
    return [Node(package='seat_inspection', executable='inspect_server', output='screen',
                 parameters=[scan] + ([{'output_dir': folder}] if folder else []))]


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
        DeclareLaunchArgument('optimize_load', default_value='true',
                              description='faster Load transfer (motion_server)'),
        DeclareLaunchArgument('speed', default_value='100',
                              description='start speed % (task_manager)'),
        DeclareLaunchArgument('scan_dir', default_value='',
                              description='inspection scan folder (empty = seat_scan.yaml)'),
        Node(package='seat_task', executable='task_manager', output='screen',
             parameters=[{'speed_pct': ParameterValue(LaunchConfiguration('speed'),
                                                      value_type=int)}]),
        Node(package='seat_motion', executable='motion_server', output='screen',
             parameters=[{'real': real, 'rg2_ip': LaunchConfiguration('rg2_ip'),
                          'optimize_load': ParameterValue(
                              LaunchConfiguration('optimize_load'), value_type=bool)}]),
        Node(package='seat_motion', executable='mark_server', output='screen',
             parameters=[{'virtual': virtual}]),
        OpaqueFunction(function=inspect_server, args=[scan]),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(ui),
                                 condition=IfCondition(LaunchConfiguration('ui'))),
    ])
