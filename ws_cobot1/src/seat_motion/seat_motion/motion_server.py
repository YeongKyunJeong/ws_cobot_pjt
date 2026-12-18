"""ROS 2 entry point for the cushion motion server."""
import rclpy
from rclpy.executors import MultiThreadedExecutor

from .motion_server_VR19 import MotionServer as VR19, plan

__all__ = ['MotionServer', 'main', 'plan']


class MotionServer(VR19):
    def __init__(self):
        super().__init__()
        from .home_action import HomeServer
        self.home_action = HomeServer(self)       # /motion/home, real and virtual
        if self.real:
            from .load_action import LoadServer
            from .unload.server import UnloadServer
            from .grip_weight import GripWeight
            self.weight = GripWeight(self)
            self.unload = UnloadServer(self)
            self.load = LoadServer(self)
            self.get_logger().info('UI 통합 모드 /motion/load, /motion/unload 대기 중')
        else:
            self.get_logger().info('real=False 로봇 동작 액션 비활성화')


def main(args=None):
    rclpy.init(args=args)
    node = MotionServer()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        executor.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
