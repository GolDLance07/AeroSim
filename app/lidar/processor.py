
"""Processes raw Gazebo LiDAR scans into perception results."""

import math

from app.lidar.config import (
    MAX_SCAN_AGE_SECONDS,
    PROXIMITY_THRESHOLD_M,
    CRITICAL_THRESHOLD_M,
    SECTORS_DEGREES,
)
from app.lidar.models import ScanResult, SectorResult


def normalize_angle(angle_deg):
    """Normalize an angle to the range [-180, 180)."""
    return (angle_deg + 180.0) % 360.0 - 180.0


def get_sector(angle_deg):
    """Return the sector containing an angle."""
    angle = normalize_angle(angle_deg)

    for name, (start, end) in SECTORS_DEGREES.items():
        if name == "rear":
            if angle >= start or angle < end:
                return name
        elif start <= angle < end:
            return name

    return None


def process_scan(msg, scan_age_seconds=0.0):
    """Convert one LaserScan message into a ScanResult."""

    result = ScanResult()

    # Always initialize all six sectors.
    result.sectors = {
        name: SectorResult() for name in SECTORS_DEGREES
    }

    # Reject a missing message.
    if msg is None:
        return result

    # Validate scan age.
    try:
        scan_age_seconds = float(scan_age_seconds)
    except (TypeError, ValueError):
        return result

    result.scan_age_seconds = scan_age_seconds

    if (
        not math.isfinite(scan_age_seconds)
        or scan_age_seconds < 0
        or scan_age_seconds > MAX_SCAN_AGE_SECONDS
    ):
        return result

    # Safely retrieve required message fields.
    try:
        ranges = list(msg.ranges)
        angle_min = float(msg.angle_min)
        angle_step = float(msg.angle_step)
        range_min = float(msg.range_min)
        range_max = float(msg.range_max)

    except (AttributeError, TypeError, ValueError):
        return result

    result.total_returns = len(ranges)

    # Validate scan metadata.
    if not math.isfinite(angle_min):
        return result

    if not math.isfinite(angle_step) or angle_step <= 0:
        return result

    if not math.isfinite(range_min):
        return result

    if not math.isfinite(range_max):
        return result

    if range_min < 0 or range_max <= range_min:
        return result

    if not ranges:
        return result

    sector_readings = {
        name: [] for name in SECTORS_DEGREES
    }

    valid_readings = []

    for index, distance in enumerate(ranges):

        try:
            distance = float(distance)
        except (TypeError, ValueError):
            continue

        if not math.isfinite(distance):
            continue

        if not range_min <= distance <= range_max:
            continue

        angle_rad = angle_min + index * angle_step
        angle_deg = normalize_angle(math.degrees(angle_rad))

        valid_readings.append((distance, angle_deg))

        sector = get_sector(angle_deg)

        if sector is not None:
            sector_readings[sector].append(distance)

    result.valid_returns = len(valid_readings)

    # No valid measurements means an invalid perception scan.
    if not valid_readings:
        return result

    result.scan_valid = True

    nearest_distance, nearest_angle = min(
        valid_readings,
        key=lambda reading: reading[0]
    )

    result.nearest_obstacle_m = nearest_distance
    result.nearest_angle_deg = nearest_angle

    result.obstacle_detected = (
        nearest_distance <= PROXIMITY_THRESHOLD_M
    )

    result.critical = (
        nearest_distance <= CRITICAL_THRESHOLD_M
    )

    # Calculate the nearest valid return in every sector.
    for name, readings in sector_readings.items():

        if readings:
            nearest = min(readings)

            result.sectors[name] = SectorResult(
                nearest_distance_m=nearest,
                valid_returns=len(readings),
                obstacle_detected=(
                    nearest <= PROXIMITY_THRESHOLD_M
                ),
                critical=(
                    nearest <= CRITICAL_THRESHOLD_M
                ),
            )

    return result

