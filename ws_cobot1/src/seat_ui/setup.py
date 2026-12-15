from setuptools import find_packages, setup

package_name = 'seat_ui'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='lee',
    maintainer_email='lee@todo.todo',
    description='ui_bridge: FastAPI + rclpy, the only node between ROS and the React screens (topics -> SQLite -> WebSocket/REST, buttons -> /cell services)',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'ui_bridge = seat_ui.ui_bridge:main'
        ],
    },
)
