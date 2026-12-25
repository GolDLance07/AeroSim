"""Geographical boundary calculations for AeroSim."""

import math

from app.geofence.config import FENCE_RADIUS_M, WARNING_DISTANCE_M

EARTH_RADIUS_M = 6_371_000.0


def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate the great-circle distance between two GPS coordinates."""

    lat1, lon1, lat2, lon2 = map(
        math.radians, (lat1, lon1, lat2, lon2)
    )

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return EARTH_RADIUS_M * c


def classify_position(distance_m):
    """Classify a UAV position relative to the configured geofence."""

    if distance_m >= FENCE_RADIUS_M:
        return "BREACH"

    if distance_m >= FENCE_RADIUS_M - WARNING_DISTANCE_M:
        return "APPROACHING"

    return "INSIDE"


def evaluate_position(home_lat, home_lon, current_lat, current_lon):
    """Calculate distance and return the corresponding geofence state."""

    distance = calculate_distance(
        home_lat, home_lon, current_lat, current_lon
    )

    return {
        "distance_m": distance,
        "state": classify_position(distance),
    }
