from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping
import math


class GeofenceState(str, Enum):
    INSIDE = "INSIDE"
    APPROACHING = "APPROACHING"
    BREACH = "BREACH"
    UNKNOWN = "UNKNOWN"


class ObstacleState(str, Enum):
    CLEAR = "CLEAR"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    UNKNOWN = "UNKNOWN"


class SafetyStatus(str, Enum):
    NORMAL = "NORMAL"
    GEOFENCE_WARNING = "GEOFENCE_WARNING"
    GEOFENCE_BREACH = "GEOFENCE_BREACH"
    OBSTACLE_WARNING = "OBSTACLE_WARNING"
    OBSTACLE_CRITICAL = "OBSTACLE_CRITICAL"
    MULTIPLE_HAZARDS = "MULTIPLE_HAZARDS"
    SENSOR_DEGRADED = "SENSOR_DEGRADED"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class GeofenceInput:
    state: GeofenceState
    gps_valid: bool
    distance_m: float | None = None


@dataclass(frozen=True)
class LidarInput:
    nearest_obstacle_m: float | None
    obstacle_detected: bool
    scan_valid: bool
    scan_age_seconds: float
    sectors: Mapping[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class SafetyConfig:
    obstacle_warning_distance_m: float = 5.0
    obstacle_critical_distance_m: float = 1.5
    max_lidar_age_seconds: float = 1.0

    def __post_init__(self):
        values = (
            self.obstacle_warning_distance_m,
            self.obstacle_critical_distance_m,
            self.max_lidar_age_seconds,
        )
        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in values
        ):
            raise ValueError("Safety thresholds must be finite numbers.")

        if self.obstacle_warning_distance_m <= 0:
            raise ValueError("Obstacle warning distance must be positive.")
        if self.obstacle_critical_distance_m <= 0:
            raise ValueError("Obstacle critical distance must be positive.")
        if self.obstacle_critical_distance_m >= self.obstacle_warning_distance_m:
            raise ValueError("Critical distance must be less than warning distance.")
        if self.max_lidar_age_seconds <= 0:
            raise ValueError("Maximum LiDAR age must be positive.")


@dataclass(frozen=True)
class SafetyDecision:
    overall_status: SafetyStatus
    geofence_state: GeofenceState
    obstacle_state: ObstacleState
    inputs_valid: bool
    reasons: tuple[str, ...]
