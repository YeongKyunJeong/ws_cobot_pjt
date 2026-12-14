from setuptools import find_packages, setup

package_name = 'qt_hmi'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, [
            'package.xml', 'qt_hmi/cobot1_hmi.ui', 'qt_hmi/emergency_switch.jpeg',
        ]),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='BL',
    maintainer_email='ahnisinc@gmail.com',
    description='Qt HMI Example Program',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'hmi_main = qt_hmi.hmi_main:main'
        ],
    },
)
