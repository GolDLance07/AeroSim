"""Deterministic safety decisions using existing Geofence and LiDAR inputs."""

import math
from collections.abc import Mapping

from app.safety.models import (
    GeofenceInput,
    GeofenceState,
    LidarInput,
    ObstacleState,
    SafetyConfig,
    SafetyDecision,
    SafetyStatus,
)


def geofence_input_from_result(result, gps_valid):
    """Adapt the existing app.geofence.monitor.evaluate_position() result."""
    if not isinstance(gps_valid, bool) or not gps_valid:
        return GeofenceInput(GeofenceState.UNKNOWN, False)

    if not isinstance(result, Mapping):
        return GeofenceInput(GeofenceState.UNKNOWN, False)

    try:
        state = GeofenceState(result["state"])
        distance = result["distance_m"]
    except (KeyError, ValueError, TypeError):
        return GeofenceInput(GeofenceState.UNKNOWN, False)

    if state == GeofenceState.UNKNOWN:
        return GeofenceInput(GeofenceState.UNKNOWN, False)

    if (
        isinstance(distance, bool)
        or not isinstance(distance, (int, float))
        or not math.isfinite(distance)
        or distance < 0
    ):
        return GeofenceInput(GeofenceState.UNKNOWN, False)

    return GeofenceInput(state, True, float(distance))


def evaluate_geofence(data):
    if not isinstance(data, GeofenceInput) or data.gps_valid is not True:
        return GeofenceState.UNKNOWN, ["GPS data is missing or invalid."]

    if not isinstance(data.state, GeofenceState):
        return GeofenceState.UNKNOWN, ["Geofence state is invalid."]

    if data.state == GeofenceState.UNKNOWN:
        return GeofenceState.UNKNOWN, ["Geofence state is unknown."]

    if data.distance_m is not None:
        if (
            isinstance(data.distance_m, bool)
            or not isinstance(data.distance_m, (int, float))
            or not math.isfinite(data.distance_m)
            or data.distance_m < 0
        ):
            return GeofenceState.UNKNOWN, ["Geofence distance is invalid."]

    return data.state, [f"Geofence state: {data.state.value}."]


def evaluate_lidar(data, config):
    if not isinstance(data, LidarInput):
        return ObstacleState.UNKNOWN, ["LiDAR data is missing or invalid."]

    if data.scan_valid is not True:
        return ObstacleState.UNKNOWN, ["LiDAR scan is invalid."]

    age = data.scan_age_seconds
    if (
        isinstance(age, bool)
        or not isinstance(age, (int, float))
        or not math.isfinite(age)
        or age < 0
    ):
        return ObstacleState.UNKNOWN, ["LiDAR scan age is invalid."]

    if age > config.max_lidar_age_seconds:
        return ObstacleState.UNKNOWN, ["LiDAR scan is stale."]

    if not isinstance(data.obstacle_detected, bool):
        return ObstacleState.UNKNOWN, ["Obstacle detection flag is invalid."]

    distance = data.nearest_obstacle_m

    if data.obstacle_detected:
        if (
            isinstance(distance, bool)
            or not isinstance(distance, (int, float))
            or not math.isfinite(distance)
            or distance < 0
        ):
            return ObstacleState.UNKNOWN, [
                "Obstacle detected but its distance is invalid."
            ]

        if distance <= config.obstacle_critical_distance_m:
            return ObstacleState.CRITICAL, [
                f"Critical obstacle at {distance:.2f} m."
            ]

        if distance <= config.obstacle_warning_distance_m:
            return ObstacleState.WARNING, [
                f"Obstacle warning at {distance:.2f} m."
            ]

        return ObstacleState.CLEAR, [
            f"Nearest obstacle is outside warning range ({distance:.2f} m)."
        ]

    if distance is not None:
        return ObstacleState.UNKNOWN, [
            "LiDAR reports no obstacle but provides a distance."
        ]

    return ObstacleState.CLEAR, ["No obstacle detected in the valid scan."]


def decide_safety(geofence, lidar, config=None):
    config = config or SafetyConfig()
    reasons = []

    if geofence is None:
        geofence_state = GeofenceState.UNKNOWN
        reasons.append("Geofence input is missing.")
    else:
        geofence_state, messages = evaluate_geofence(geofence)
        reasons.extend(messages)

    if lidar is None:
        obstacle_state = ObstacleState.UNKNOWN
        reasons.append("LiDAR input is missing.")
    else:
        obstacle_state, messages = evaluate_lidar(lidar, config)
        reasons.extend(messages)

    geofence_hazard = geofence_state in (
        GeofenceState.APPROACHING,
        GeofenceState.BREACH,
    )
    obstacle_hazard = obstacle_state in (
        ObstacleState.WARNING,
        ObstacleState.CRITICAL,
    )

    inputs_valid = (
        geofence_state != GeofenceState.UNKNOWN
        and obstacle_state != ObstacleState.UNKNOWN
    )

    if geofence_hazard and obstacle_hazard:
        status = SafetyStatus.MULTIPLE_HAZARDS
    elif geofence_state == GeofenceState.BREACH:
        status = SafetyStatus.GEOFENCE_BREACH
    elif obstacle_state == ObstacleState.CRITICAL:
        status = SafetyStatus.OBSTACLE_CRITICAL
    elif geofence_state == GeofenceState.APPROACHING:
        status = SafetyStatus.GEOFENCE_WARNING
    elif obstacle_state == ObstacleState.WARNING:
        status = SafetyStatus.OBSTACLE_WARNING
    elif not inputs_valid:
        status = SafetyStatus.SENSOR_DEGRADED
    elif (
        geofence_state == GeofenceState.INSIDE
        and obstacle_state == ObstacleState.CLEAR
    ):
        status = SafetyStatus.NORMAL
    else:
        status = SafetyStatus.UNKNOWN

    if not inputs_valid:
        reasons.append(
            "One or more safety inputs are unavailable or unreliable."
        )

    return SafetyDecision(
        overall_status=status,
        geofence_state=geofence_state,
        obstacle_state=obstacle_state,
        inputs_valid=inputs_valid,
        reasons=tuple(reasons),
    )
