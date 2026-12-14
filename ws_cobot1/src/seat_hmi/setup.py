from setuptools import find_packages, setup

package_name = 'seat_hmi'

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
    description='hmi_node: PyQt operator HMI (start/stop/reset/mode/calibration, 10-step progress, live heatmap and estimated circle)',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'hmi_node = seat_hmi.hmi_node:main'
        ],
    },
)
