from setuptools import find_packages, setup

package_name = 'seat_motion'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/config', ['config/grip_weight.json']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='lee',
    maintainer_email='lee@todo.todo',
    description='motion_server: robot actions (press, load curve, force control, gripper)',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'calibrate_weight = seat_motion.calibrate_weight:main',
            'calibrate_lift = seat_motion.calibrate_lift:main',
            'motion_server = seat_motion.motion_server:main',
            'cancel_panel = seat_motion.vr16_cancel:main',
            'marking = seat_motion.marking:main',
            'mark_server = seat_motion.mark_server:main',
        ],
    },
)
