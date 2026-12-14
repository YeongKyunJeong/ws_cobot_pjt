from setuptools import find_packages, setup

package_name = 'seat_calib'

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
    description='calib_manager: start-up calibration (measurement-chain coefficients, per-pose tare table, reference map), publishes /calib/params, monitors seating check and requests recalibration',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'calib_manager = seat_calib.calib_manager:main'
        ],
    },
)
