# hmi_gui.py
import os

from ament_index_python.packages import get_package_share_directory
from PyQt5 import QtWidgets, uic
from PyQt5.QtCore import Qt


class RobotGUI(QtWidgets.QMainWindow):

    def __init__(self, hmi_ros2):

        super().__init__()

        # ====================================
        # UI
        # ====================================

        package_share_directory = get_package_share_directory("qt_hmi")

        ui_file = os.path.join(package_share_directory, "cobot1_hmi.ui")

        uic.loadUi(ui_file, self)

        self.node = hmi_ros2

        self.node.set_gui(self)

        # ====================================
        # Slider 상태
        # ====================================

        self.slider_initialized = False

        self.sliders = [
            self.slider_j1,
            self.slider_j2,
            self.slider_j3,
            self.slider_j4,
            self.slider_j5,
            self.slider_j6,
        ]

        # ====================================
        # Button
        # ====================================

        self.btn_start.clicked.connect(self.start_robot)
        self.btn_pause.clicked.connect(self.pause_robot)
        self.btn_resume.clicked.connect(self.resume_robot)
        self.btn_estop.clicked.connect(self.emergency_stop)

        # ====================================
        # Position Button
        # ====================================

        self.btn_home.clicked.connect(self.move_home)
        self.btn_pick.clicked.connect(self.move_pick)
        self.btn_place.clicked.connect(self.move_place)
        self.btn_work.clicked.connect(self.move_work)

        # ====================================
        # Mode
        # ====================================

        self.combo_mode.currentTextChanged.connect(self.change_mode)

        # ====================================
        # Joint Slider
        # ====================================

        for index, slider in enumerate(self.sliders):

            slider.sliderReleased.connect(
                lambda index=index: self.joint_changed(
                    index, self.sliders[index].value()
                )
            )

        # ====================================
        # Slider 초기화
        # ====================================

        self.initialize_slider()

    # ====================================
    # Slider 초기 설정
    # ====================================

    def initialize_slider(self):

        for slider in self.sliders:

            slider.setOrientation(Qt.Vertical)

            slider.setMinimum(-180)
            slider.setMaximum(180)

            slider.setValue(0)

    # ====================================
    # Robot Start
    # ====================================

    def start_robot(self):

        self.node.publish_start()

    # ====================================
    # Robot Pause
    # ====================================

    def pause_robot(self):

        self.node.publish_pause()

    # ====================================
    # Resume
    # ====================================

    def resume_robot(self):

        self.node.publish_resume()

    # ====================================
    # Emergency Stop
    # ====================================

    def emergency_stop(self):

        self.node.publish_estop()

    # ====================================
    # Mode
    # ====================================

    def change_mode(self, mode):

        self.node.publish_mode(mode)

    # ====================================
    # Joint Slider
    # ====================================

    def joint_changed(self, index, value):

        # ====================================
        # 실제 JointState를 아직 받지 못했다면 실행하지 않음
        # ====================================

        if not self.slider_initialized:

            self.write_log("Joint command ignored: " "waiting for robot JointState")

            return

        # ====================================
        # 현재 실제 로봇 위치
        #
        # node.current_joint = rad
        # ====================================

        current_joint_rad = self.node.current_joint.copy()

        if len(current_joint_rad) != 6:

            self.write_log("Invalid current joint data")

            return

        # ====================================
        # rad -> degree
        # ====================================

        joint_position = [p * 180.0 / 3.141592653589793 for p in current_joint_rad]

        # ====================================
        # 변경된 Joint만 목표값으로 변경
        # ====================================

        joint_position[index] = float(value)

        # ====================================
        # Log
        # ====================================

        self.write_log(f"Move J{index + 1} -> " f"{value:.1f} deg")

        # ====================================
        # MoveJoint
        # ====================================

        success = self.node.move_joint(joint_position, velocity=20.0, acceleration=20.0)

        if not success:

            self.write_log("MoveJoint request failed")

    # ====================================
    # 실제 Robot Joint Position -> Slider
    # ====================================

    def update_joint_position(self, joint_deg):

        if len(joint_deg) < 6:

            return

        # ====================================
        # 실제 JointState를 최초로 받은 상태
        # ====================================

        self.slider_initialized = True

        # ====================================
        # Slider가 현재 사용자의 조작 중이면
        # 실제 JointState로 덮어쓰지 않음
        # ====================================

        for i, slider in enumerate(self.sliders):

            if slider.isSliderDown():

                continue

            value = int(round(joint_deg[i]))

            value = max(slider.minimum(), min(slider.maximum(), value))

            slider.blockSignals(True)

            slider.setValue(value)

            slider.blockSignals(False)

    # ====================================
    # Robot Information
    # ====================================

    def update_robot_status(self, status, mode, battery, voltage, cpu, temperature):

        self.lbl_status.setText(str(status))
        self.lbl_mode.setText(str(mode))
        self.lbl_battery.setText(f"{battery:.1f} %")
        self.lbl_voltage.setText(f"{voltage:.2f} V")
        self.lbl_cpu.setText(f"{cpu:.1f} %")
        self.lbl_temp.setText(f"{temperature:.1f} ℃")

    # ====================================
    # IMU
    # ====================================

    def update_imu(self, roll, pitch, yaw, ax, ay, az, gx, gy, gz):

        self.lbl_roll.setText(f"{roll:.2f}")
        self.lbl_pitch.setText(f"{pitch:.2f}")
        self.lbl_yaw.setText(f"{yaw:.2f}")
        self.lbl_ax.setText(f"{ax:.2f}")
        self.lbl_ay.setText(f"{ay:.2f}")
        self.lbl_az.setText(f"{az:.2f}")
        self.lbl_gx.setText(f"{gx:.2f}")
        self.lbl_gy.setText(f"{gy:.2f}")
        self.lbl_gz.setText(f"{gz:.2f}")

    # ====================================
    # Home
    # ====================================

    def move_home(self):

        if not self.slider_initialized:

            self.write_log("Home command ignored: " "waiting for JointState")

            return

        position = [0.0, 0.0, 90.0, 0.0, 90.0, 0.0]

        self.node.move_joint(position, velocity=20.0, acceleration=20.0)

    # ====================================
    # Pick
    # ====================================

    def move_pick(self):

        if not self.slider_initialized:

            self.write_log("Pick position command ignored: " "waiting for JointState")

            return

        position = [0.0, 0.0, 60.0, 0.0, 90.0, 0.0]

        self.node.move_joint(position, velocity=20.0, acceleration=20.0)

        self.write_log("Pick position is completed")

    # ====================================
    # Place
    # ====================================

    def move_place(self):

        if not self.slider_initialized:
            self.write_log("Place position command ignored: " "waiting for JointState")

            return

        position = [0.0, 0.0, 110.0, 0.0, 60.0, 0.0]

        self.node.move_joint(position, velocity=20.0, acceleration=20.0)

        self.write_log("Place position is completed")

    # ====================================
    # Work
    # ====================================

    def move_work(self):

        self.write_log("Work position is not configured yet")

    # ====================================
    # System Log
    # ====================================

    def write_log(self, text):

        self.text_log.append(str(text))

    # ====================================
    # Close
    # ====================================

    def closeEvent(self, event):

        self.node.shutdown()

        event.accept()
