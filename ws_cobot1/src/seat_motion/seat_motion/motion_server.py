"""ROS 2 entry point for the current version of the cushion motion server."""

from .motion_server_VR19 import MotionServer, main, plan

__all__ = ['MotionServer', 'main', 'plan']


if __name__ == '__main__':
    main()
