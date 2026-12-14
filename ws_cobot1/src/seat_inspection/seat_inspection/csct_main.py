"""ROS 2 실행 진입점. 설정에 따라 좌표 미리보기 또는 실제 측정을 시작한다."""

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions

from .scan import measurement_points, save_scan
from .settings import read_settings


# ROS 노드를 열고 스캔 또는 미리보기를 실행한 뒤 종료 상태를 반환한다.
def main(args=None):
    """Run one scan using the existing csct_main console entry point."""
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = Node('seat_measurement')
    try:
        settings = read_settings(node)
        points = measurement_points(settings)
        if settings['execute']:
            save_scan(node, settings, points)
        else:
            node.get_logger().info(f'Coordinate preview: {len(points)} points')
            for point in points:
                print(f"[{point['row']}, {point['col']}] {point['target_pose']}")
            if settings['force_test']:
                z = settings['start_pose'][2]
                end_z = z - settings['descent_depth_mm']
                print(f'Force test: BASE Z {z:g} → {end_z:g} → {z:g} mm')
        return 0
    except (Exception, KeyboardInterrupt) as error:
        node.get_logger().error(str(error) or type(error).__name__)
        return 1
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    raise SystemExit(main())
