"""
ui_bridge 노드: PyQt HMI 안에 rclpy 노드가 같이 있습니다 (계약서 ui_bridge).

실행: ``ros2 run seat_ui ui_bridge``. 토픽 이름은 ``--ros-args -p 이름:=값``으로 바꿉니다.
"""

import sys

import rclpy
from rclpy.utilities import remove_ros_args

from .app import MainWindow, make_app, show_window, start_web


def main(args=None):
    rclpy.init(args=args)
    from .ros_backend import RosBackend
    app = make_app(remove_ros_args(sys.argv))
    backend = RosBackend()
    window = MainWindow(backend)
    web = start_web(window.web_state, int(backend.params['web_port']),
                    backend.node.get_logger().info)
    show_window(window)
    code = app.exec_()
    if web:
        web.stop()
    backend.shutdown()
    rclpy.try_shutdown()
    sys.exit(code)


if __name__ == '__main__':
    main()
