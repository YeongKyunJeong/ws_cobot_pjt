"""Shared YAML defaults for the ROS node and offline measurement analysis."""

from pathlib import Path

import yaml


def config_path():
    """Resolve the source tree or the installed ament package."""
    source = Path(__file__).resolve().parents[1] / 'config' / 'seat_scan.yaml'
    if source.is_file():
        return source
    from ament_index_python.packages import get_package_share_directory
    return Path(get_package_share_directory('seat_inspection')) / 'config' / 'seat_scan.yaml'


DEFAULTS = yaml.safe_load(config_path().read_text(encoding='utf-8'))['/**']['ros__parameters']


def value(settings, name):
    """Use saved or ROS-overridden values first, including for historical scans."""
    return settings[name] if name in settings else DEFAULTS[name]
