from glob import glob

from setuptools import find_packages, setup

package_name = 'seat_ui'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    package_data={'seat_ui.web': ['static/*']},     # 작업자용 웹 화면 파일
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml', 'README.md']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='lee',
    maintainer_email='lee@todo.todo',
    description='ui_bridge: PyQt HMI with an rclpy node (buttons -> /cell services, '
                'topics -> screen and SQLite history)',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'ui_bridge = seat_ui.ui_bridge:main',
            'ui_bridge_demo = seat_ui.app:demo_main',
        ],
    },
)
