
"""Classifies LiDAR perception results."""

from enum import Enum

from app.lidar.models import ScanResult


class DetectionStatus(str, Enum):
    INVALID_SCAN = "invalid_scan"
    CLEAR = "clear"
    OBSTACLE = "obstacle_detected"
    CRITICAL = "critical_obstacle"


def detect_obstacles(result: ScanResult):
    """Classify a processed LiDAR scan."""

    if not result.scan_valid:
        return DetectionStatus.INVALID_SCAN

    if result.nearest_obstacle_m is None:
        return DetectionStatus.INVALID_SCAN

    if result.critical:
        return DetectionStatus.CRITICAL

    if result.obstacle_detected:
        return DetectionStatus.OBSTACLE

    return DetectionStatus.CLEAR
