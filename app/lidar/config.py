
"""Configuration for the AeroSim LiDAR perception module."""

TOPIC = "/aerosim/lidar/scan"

# LiDAR sensor specifications from the existing SDF.
EXPECTED_SAMPLES = 360
MIN_RANGE_M = 0.2
MAX_RANGE_M = 20.0

# Detection thresholds (metres).
PROXIMITY_THRESHOLD_M = 3.0
CRITICAL_THRESHOLD_M = 1.0

# A scan older than this is considered stale.
MAX_SCAN_AGE_SECONDS = 0.5

# Angles are measured in the LiDAR sensor frame.
# Positive angles are left; negative angles are right.
# All sectors use [start, end), except rear which wraps
# around the -180/+180 degree boundary.
SECTORS_DEGREES = {
    "front": (-30, 30),
    "front_left": (30, 90),
    "left": (90, 150),
    "rear": (150, -150),
    "right": (-150, -90),
    "front_right": (-90, -30),
}

