"""ui_bridge (PyQt HMI) 실행. 토픽 이름은 launch 인자로 바꿉니다."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    args = [
        DeclareLaunchArgument('joint_states_topic', default_value='/dsr01/joint_states'),
        DeclareLaunchArgument('gripper_topic', default_value='/onrobot_joint_states'),
        DeclareLaunchArgument(
            'joint_torque_service',
            default_value='/dsr01/dsr_controller2/aux_control/get_joint_torque'),
        DeclareLaunchArgument('slot_count', default_value='2'),    # 웹 대기열 칸 수
        DeclareLaunchArgument('web_port', default_value='8080'),   # 작업자용 웹 화면 (0이면 끔)
        # 두산 서비스를 묻는 빈도 (Hz, 0이면 안 읽음). 핑이 튀면 낮춰 보세요
        DeclareLaunchArgument('motion_poll_hz', default_value='5.0'),   # 손끝 속도
        DeclareLaunchArgument('torque_poll_hz', default_value='5.0'),   # 관절 토크 (보일 때만)
        # cell.launch의 mode를 그대로 받습니다: virtual이면 수동 조작 그리퍼 명령을 가상 노드 형식(rad)으로
        DeclareLaunchArgument('mode', default_value='real', description='real | virtual'),
        DeclareLaunchArgument('manual_control', default_value='true',
                              description='수동 조작 탭 (false면 관절 · 그리퍼를 움직이지 않음)'),
    ]
    virtual = PythonExpression(["'", LaunchConfiguration('mode'), "' != 'real'"])
    node = Node(
        package='seat_ui', executable='ui_bridge', name='ui_bridge', output='screen',
        parameters=[{name: LaunchConfiguration(name) for name in
                     ('joint_states_topic', 'gripper_topic', 'joint_torque_service')},
                    {name: ParameterValue(LaunchConfiguration(name), value_type=int)
                     for name in ('web_port', 'slot_count')},
                    {name: ParameterValue(LaunchConfiguration(name), value_type=float)
                     for name in ('motion_poll_hz', 'torque_poll_hz')},
                    {'manual_control': ParameterValue(LaunchConfiguration('manual_control'),
                                                      value_type=bool),
                     'gripper_virtual': ParameterValue(virtual, value_type=bool)}])
    return LaunchDescription(args + [node])
