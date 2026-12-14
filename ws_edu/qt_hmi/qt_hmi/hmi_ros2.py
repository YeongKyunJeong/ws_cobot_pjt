# hmi_ros2.py
import math

from dsr_msgs2.msg import RobotState
from dsr_msgs2.srv import MoveJoint
from rclpy.node import Node
from rclpy.qos import QoSProfile
from sensor_msgs.msg import JointState
from std_msgs.msg import Bool, String
from std_srvs.srv import Trigger


class RobotNode(Node):
    def __init__(self):

        super().__init__("hmi_gui_node")

        self.gui = None

        qos = QoSProfile(depth=10)

        # ====================================
        # Publisher
        # ====================================

        self.start_pub  = self.create_publisher(Bool, "/robot/start", qos)
        self.pause_pub  = self.create_publisher(Bool, "/robot/pause", qos)
        self.resume_pub = self.create_publisher(Bool, "/robot/resume", qos)
        self.estop_pub  = self.create_publisher(Bool, "/robot/estop", qos)
        self.mode_pub   = self.create_publisher(String, "/robot/mode", qos)

        # ====================================
        # Subscriber
        # ====================================

        self.joint_sub = self.create_subscription(
            JointState, "/dsr01/joint_states", self.joint_callback, qos
        )

        self.state_sub = self.create_subscription(
            RobotState, "/dsr01/state", self.state_callback, qos
        )

        # ====================================
        # Doosan MoveJoint Service
        # ====================================

        self.move_joint_client = self.create_client(
            MoveJoint, "/dsr01/dsr_controller2/motion/move_joint"
        )

        # ====================================
        # Stop Service
        # ====================================

        self.stop_client = self.create_client(Trigger, "/dsr01/stop")

        # ====================================
        # Current Joint
        #
        # JointState.position = rad
        # ====================================

        self.current_joint = [0.0] * 6

        self.get_logger().info("Doosan M0609 ROS2 Node Started")

        # ====================================
        # Service 상태 확인 Timer
        # ====================================

        self.service_check_timer = self.create_timer(1.0, self.check_services)

    # ====================================
    # GUI
    # ====================================

    def set_gui(self, gui):

        self.gui = gui

    # ====================================
    # Service 상태 확인
    # ====================================

    def check_services(self):

        move_ready = self.move_joint_client.service_is_ready()

        stop_ready = self.stop_client.service_is_ready()

        if move_ready:
            self.get_logger().debug("MoveJoint service READY")

        else:
            self.get_logger().warn(
                "Waiting for /dsr01/dsr_controller2/motion/move_joint"
            )

        if stop_ready:
            self.get_logger().debug("Stop service READY")

    # ====================================
    # Robot Start
    # ====================================

    def publish_start(self):

        msg = Bool()
        msg.data = True

        self.start_pub.publish(msg)

        self.log("Robot Start")

    # ====================================
    # Robot Pause
    # ====================================

    def publish_pause(self):

        msg = Bool()
        msg.data = True

        self.pause_pub.publish(msg)

        self.log("Robot Stop")

    # ====================================
    # Robot Resume
    # ====================================

    def publish_resume(self):

        msg = Bool()
        msg.data = True

        self.resume_pub.publish(msg)

        self.log("Robot Resume")

    # ====================================
    # Emergency Stop
    # ====================================

    def publish_estop(self):

        msg = Bool()
        msg.data = True

        self.estop_pub.publish(msg)

        self.log("Emergency Stop")

    # ====================================
    # Shutdown / Stop Service
    # ====================================

    def publish_shutdown(self):

        if not self.stop_client.service_is_ready():
            self.log("/dsr01/stop service is not ready")

            return

        request = Trigger.Request()

        future = self.stop_client.call_async(request)

        future.add_done_callback(self.stop_response_callback)

        self.log("Robot Stop Service Request Sent")

    # ====================================
    # Stop Response
    # ====================================

    def stop_response_callback(self, future):

        try:
            response = future.result()

            if response.success:
                self.log("Robot Stop Service SUCCESS")

            else:
                self.log(f"Robot Stop Service FAILED: {response.message}")

        except Exception as e:
            self.get_logger().error(f"Stop service error: {e}")

            self.log(f"Stop service error: {e}")

    # ====================================
    # Mode
    # ====================================

    def publish_mode(self, mode):

        msg = String()
        msg.data = mode

        self.mode_pub.publish(msg)

        self.log(f"Robot Mode: {mode}")

    # ====================================
    # Move Joint
    # ====================================

    def move_joint(self, position, velocity=20.0, acceleration=20.0):

        # ====================================
        # 입력값 검사
        # ====================================

        if position is None:
            self.log("MoveJoint FAILED: position is None")

            return False

        if len(position) != 6:
            self.log(f"MoveJoint FAILED: invalid joint count = {len(position)}")

            return False

        # ====================================
        # 현재 Service 상태 확인
        # ====================================

        if not self.move_joint_client.service_is_ready():
            self.log(
                "MoveJoint FAILED: "
                "/dsr01/dsr_controller2/motion/move_joint service unavailable"
            )

            return False

        # ====================================
        # 값 정리
        # ====================================

        joint_position = [float(p) for p in position]

        velocity = float(velocity)
        acceleration = float(acceleration)

        # ====================================
        # MoveJoint Request
        # ====================================

        request = MoveJoint.Request()

        request.pos = joint_position

        request.vel = velocity
        request.acc = acceleration

        request.time = 0.0
        request.radius = 0.0

        # ABSOLUTE
        request.mode = 0

        # DUPLICATE
        request.blend_type = 0

        # SYNC
        request.sync_type = 0

        # ====================================
        # Log
        # ====================================

        self.log(
            "MoveJoint Request: "
            f"J1={joint_position[0]:.1f}, "
            f"J2={joint_position[1]:.1f}, "
            f"J3={joint_position[2]:.1f}, "
            f"J4={joint_position[3]:.1f}, "
            f"J5={joint_position[4]:.1f}, "
            f"J6={joint_position[5]:.1f}"
        )

        # ====================================
        # Service Call
        # ====================================

        future = self.move_joint_client.call_async(request)

        future.add_done_callback(self.move_joint_response_callback)

        return True

    # ====================================
    # MoveJoint Response
    # ====================================

    def move_joint_response_callback(self, future):

        try:
            response = future.result()

            if response.success:
                self.log("MoveJoint SUCCESS")

            else:
                self.log("MoveJoint FAILED")

        except Exception as e:
            self.get_logger().error(f"MoveJoint service call failed: {e}")

            self.log(f"MoveJoint service call failed: {e}")

    # ====================================
    # JointState Callback
    # ====================================

    def joint_callback(self, msg):

        if len(msg.position) < 6:
            self.get_logger().warn("JointState does not contain 6 joints")

            return

        # ====================================
        # rad
        # ====================================

        self.current_joint = list(msg.position[:6])

        # ====================================
        # rad -> degree
        # ====================================

        joint_deg = [math.degrees(p) for p in self.current_joint]

        # ====================================
        # GUI
        # ====================================

        if self.gui is not None:
            self.gui.update_joint_position(joint_deg)

    # ====================================
    # Robot State Callback
    # ====================================

    def state_callback(self, msg):

        if self.gui is None:
            return

        self.gui.update_robot_status(
            msg.robot_state, msg.robot_state, 0.0, 0.0, 0.0, 0.0
        )

    # ====================================
    # Log
    # ====================================

    def log(self, text):

        self.get_logger().info(str(text))

        if self.gui is not None:
            self.gui.write_log(str(text))

    # ====================================
    # Shutdown
    # ====================================

    def shutdown(self):

        self.get_logger().info("ROS shutdown")

