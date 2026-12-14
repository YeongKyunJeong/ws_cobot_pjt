from setuptools import find_packages, setup

package_name = 'seat_test'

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
    maintainer='JYK',
    maintainer_email='stararia9999@gmail.com',
    description='Car Seat Cushion Test Program',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'csct_main = seat_test.csct_main:main',
            'fake_evaluate = seat_test.fake_evaluate:main',
            'tc_recorder = seat_test.tc_recorder:main',
            'fake_publisher = seat_test.fake_publisher:main',
        ],
    },
)
