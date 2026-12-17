"""ui_bridge (PyQt HMI) 실행. 토픽 이름은 launch 인자로 바꿉니다."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    args = [
        DeclareLaunchArgument('joint_states_topic', default_value='/dsr01/joint_states'),
        DeclareLaunchArgument('gripper_topic', default_value='/onrobot_joint_states'),
        DeclareLaunchArgument(
            'joint_torque_service',
            default_value='/dsr01/dsr_controller2/aux_control/get_joint_torque'),
        DeclareLaunchArgument('web_port', default_value='8080'),   # 작업자용 웹 화면 (0이면 끔)
    ]
    node = Node(
        package='seat_ui', executable='ui_bridge', name='ui_bridge', output='screen',
        parameters=[{name: LaunchConfiguration(name) for name in
                     ('joint_states_topic', 'gripper_topic', 'joint_torque_service')},
                    {'web_port': ParameterValue(LaunchConfiguration('web_port'), value_type=int)}])
    return LaunchDescription(args + [node])
