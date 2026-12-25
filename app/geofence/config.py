"""Configuration for the AeroSim geofence monitoring system."""

# Geofence geometry
FENCE_RADIUS_M = 40.0
WARNING_DISTANCE_M = 5.0

# GPS validation
MIN_GPS_FIX_TYPE = 3
MAX_GPS_AGE_SECONDS = 2.0

# MAVLink connection
MAVLINK_CONNECTION = "udp:127.0.0.1:14550"

# Monitoring
MONITOR_INTERVAL_SECONDS = 0.2
