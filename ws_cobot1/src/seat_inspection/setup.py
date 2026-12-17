from setuptools import find_packages, setup

package_name = 'seat_inspection'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/config', ['config/seat_scan.yaml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='lee',
    maintainer_email='lee@todo.todo',
    description=('Seat cushion PRESS27 measurements, reference-based stiffness analysis '
                 'and adaptive CHECK9 inspection'),
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'inspection_node = seat_inspection.inspection_node:main',
            'inspect_server = seat_inspection.inspect_server:main',
            'csct_main = seat_inspection.csct_main:main',
        ],
    },
)
