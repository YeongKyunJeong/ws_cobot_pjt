# hmi_main.py

import sys

import rclpy
from PyQt5 import QtWidgets
from PyQt5.QtCore import QTimer

from qt_hmi.hmi_gui import RobotGUI
from qt_hmi.hmi_ros2 import RobotNode


def main(args=None):

    # ====================================
    # ROS2 초기화
    # ====================================
    rclpy.init(args=args)

    hmi_ros2 = RobotNode()

    # ====================================
    # Qt 초기화
    # ====================================
    app = QtWidgets.QApplication(sys.argv)

    # GUI 생성
    window = RobotGUI(hmi_ros2)

    # ROS Node <-> GUI 연결
    hmi_ros2.set_gui(window)

    window.show()

    # ====================================
    # ROS2 spin을 Qt 이벤트 루프와 함께 실행
    # ====================================
    timer = QTimer()

    def ros_spin():
        rclpy.spin_once(hmi_ros2, timeout_sec=0.0)

    timer.timeout.connect(ros_spin)
    timer.start(10)  # 10 ms = 약 100 Hz

    # ====================================
    # Qt 실행
    # ====================================
    exit_code = app.exec()

    # ====================================
    # 종료
    # ====================================
    timer.stop()

    hmi_ros2.shutdown()
    hmi_ros2.destroy_node()

    rclpy.shutdown()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
