"""MAVLink GPS telemetry interface for AeroSim."""

import time

from pymavlink import mavutil

from app.geofence.config import (
    MAVLINK_CONNECTION,
    MAX_GPS_AGE_SECONDS,
    MIN_GPS_FIX_TYPE,
)


class TelemetryError(Exception):
    """Raised when valid GPS telemetry is unavailable."""


class GPSMonitor:
    def __init__(self, connection_string=MAVLINK_CONNECTION):
        self.connection_string = connection_string
        self.connection = None

    def connect(self):
        """Connect to ArduPilot and wait for its heartbeat."""

        self.connection = mavutil.mavlink_connection(
            self.connection_string
        )

        heartbeat = self.connection.wait_heartbeat(timeout=15)

        if heartbeat is None:
            raise TelemetryError("No MAVLink heartbeat received.")

        print(
            f"Connected to MAVLink: "
            f"system={self.connection.target_system}, "
            f"component={self.connection.target_component}"
        )
    def get_home_position(self):
        """Request and return ArduPilot's configured home position."""

        if self.connection is None:
            raise TelemetryError("MAVLink connection not established.")

        self.connection.mav.command_long_send(
            self.connection.target_system,
            self.connection.target_component,
            mavutil.mavlink.MAV_CMD_REQUEST_MESSAGE,
            0,
            mavutil.mavlink.MAVLINK_MSG_ID_HOME_POSITION,
            0, 0, 0, 0, 0, 0,
        )

        message = self.connection.recv_match(
            type="HOME_POSITION",
            blocking=True,
            timeout=10,
        )

        if message is None:
            raise TelemetryError(
                "ArduPilot did not provide HOME_POSITION."
            )

        return {
            "latitude": message.latitude / 1e7,
            "longitude": message.longitude / 1e7,
            "altitude_m": message.altitude / 1000.0,
        }
    def get_position(self):
        """Return a validated GPS position."""

        if self.connection is None:
            raise TelemetryError("MAVLink connection not established.")

        deadline = time.monotonic() + MAX_GPS_AGE_SECONDS
        gps_fix = None
        position = None
        position_received_at = None

        while time.monotonic() < deadline:
            remaining = deadline - time.monotonic()

            message = self.connection.recv_match(
                type=["GPS_RAW_INT", "GLOBAL_POSITION_INT"],
                blocking=True,
                timeout=max(0.01, remaining),
            )

            if message is None:
                break

            if message.get_type() == "GPS_RAW_INT":
                gps_fix = message.fix_type

            elif message.get_type() == "GLOBAL_POSITION_INT":
                position = message
                position_received_at = time.monotonic()

            if gps_fix is not None and position is not None:
                break

        if gps_fix is None or gps_fix < MIN_GPS_FIX_TYPE:
            raise TelemetryError(
                f"GPS fix insufficient: {gps_fix}"
            )

        if position is None:
            raise TelemetryError("No GPS position received.")

        age = time.monotonic() - position_received_at

        if age > MAX_GPS_AGE_SECONDS:
            raise TelemetryError(
                f"GPS position is stale: {age:.2f}s old."
            )

        return {
            "latitude": position.lat / 1e7,
            "longitude": position.lon / 1e7,
            "altitude_m": position.relative_alt / 1000.0,
            "gps_fix_type": gps_fix,
            "age_seconds": age,
        }

    def close(self):
        """Close the MAVLink connection."""

        if self.connection is not None:
            self.connection.close()
            self.connection = None
