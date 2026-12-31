# AeroSim Central Safety Decision System

## Purpose
Combines Geofence and LiDAR safety inputs into one deterministic,
explainable safety decision.

## Modules
- `models.py`: Typed input contracts, enums, configuration and output.
- `decision_engine.py`: Geofence evaluation, obstacle evaluation and
  combined safety decisions.

## Geofence input
The Geofence provider must supply:
- `state`: INSIDE, APPROACHING, BREACH or UNKNOWN.
- `gps_valid`: Whether GPS data is valid.
- `distance_m`: Optional distance to the boundary in metres.

This module consumes Geofence data. It does not implement GPS
monitoring or boundary calculations.

## LiDAR input
The LiDAR provider must supply:
- `nearest_obstacle_m`: Nearest obstacle distance in metres.
- `obstacle_detected`: Whether an obstacle was detected.
- `scan_valid`: Whether the scan is valid.
- `scan_age_seconds`: Age of the scan in seconds.
- `sectors`: Optional directional measurements.

Existing LiDAR files are not modified.

## Decision statuses
- NORMAL
- GEOFENCE_WARNING
- GEOFENCE_BREACH
- OBSTACLE_WARNING
- OBSTACLE_CRITICAL
- MULTIPLE_HAZARDS
- SENSOR_DEGRADED
- UNKNOWN

## Default thresholds
- Obstacle warning: 5.0 metres.
- Obstacle critical: 1.5 metres.
- Maximum LiDAR age: 1.0 second.

These are provisional software defaults, not validated flight-safety
thresholds. They should be configured and validated by the project team.

## Fail-safe handling
Invalid GPS, missing inputs, invalid scans and stale scans are not
treated as safe conditions. The decision includes input validity
and explanatory reasons.

## Scope
This module reports safety conditions only. It does not issue MAVLink
commands, change flight modes, perform RTL/LAND, or implement
autonomous obstacle avoidance.

## Tests
Run from the repository root:

    python -m unittest discover -s tests -v
