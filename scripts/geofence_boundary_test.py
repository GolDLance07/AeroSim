
import csv
import math
import time
from datetime import datetime, timezone
from pathlib import Path

from pymavlink import mavutil


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

CONNECTION = "udpin:127.0.0.1:14550"

HOME_LAT = -35.3632621
HOME_LON = 149.1652374

FENCE_RADIUS_M = 40.0
TARGET_DISTANCE_M = 42.0

SPEED_MPS = 0.25
MAX_DURATION_SECONDS = 60
SEND_INTERVAL_SECONDS = 0.2

MAX_GPS_AGE_SECONDS = 2.0
MAX_START_DISTANCE_M = 35.0

LOG_DIR = Path("logs/geofence")
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / (
    f"boundary_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
)


# --------------------------------------------------
# DISTANCE
# --------------------------------------------------

def distance_m(lat1, lon1, lat2, lon2):
    radius = 6371000.0

    p1 = math.radians(lat1)
    p2 = math.radians(lat2)

    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)

    a = (
        math.sin(dp / 2) ** 2
        + math.cos(p1)
        * math.cos(p2)
        * math.sin(dl / 2) ** 2
    )

    return 2 * radius * math.asin(math.sqrt(a))


# --------------------------------------------------
# MAVLINK CONTROL
# --------------------------------------------------

def send_velocity(vehicle, north_velocity):
    vehicle.mav.set_position_target_local_ned_send(
        int(time.monotonic() * 1000) & 0xFFFFFFFF,
        vehicle.target_system,
        vehicle.target_component,
        mavutil.mavlink.MAV_FRAME_LOCAL_NED,
        0x0DC7,
        0, 0, 0,
        north_velocity, 0, 0,
        0, 0, 0,
        0, 0
    )


def stop_vehicle(vehicle):
    print("\nSending zero-velocity setpoints...")

    for _ in range(20):
        send_velocity(vehicle, 0.0)
        time.sleep(SEND_INTERVAL_SECONDS)


# --------------------------------------------------
# MAIN EXPERIMENT
# --------------------------------------------------

def main():

    vehicle = mavutil.mavlink_connection(CONNECTION)
    movement_started = False

    try:
        print("Connecting to SITL...")

        heartbeat = vehicle.wait_heartbeat(timeout=15)

        if heartbeat is None:
            raise RuntimeError("No heartbeat received.")

        armed = bool(
            heartbeat.base_mode
            & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED
        )

        if not armed:
            raise RuntimeError("Vehicle is disarmed.")

        if heartbeat.custom_mode != 4:
            raise RuntimeError("Vehicle is not in GUIDED mode.")

        print("Connected: armed and GUIDED.")

        vehicle.mav.request_data_stream_send(
            vehicle.target_system,
            vehicle.target_component,
            mavutil.mavlink.MAV_DATA_STREAM_ALL,
            10,
            1
        )

        print("Reading initial GPS position...")

        position = vehicle.recv_match(
            type="GLOBAL_POSITION_INT",
            blocking=True,
            timeout=10
        )

        if position is None:
            raise RuntimeError("No GPS position received.")

        current = (
            position.lat / 1e7,
            position.lon / 1e7
        )

        travelled = distance_m(
            HOME_LAT, HOME_LON,
            current[0], current[1]
        )

        print(f"Initial distance: {travelled:.2f} m")

        if travelled >= MAX_START_DISTANCE_M:
            raise RuntimeError(
                "Starting position is outside the permitted "
                "test starting range. No movement commanded."
            )

        print("\n--- NATIVE GEOFENCE BOUNDARY TEST ---")
        print(f"Native fence radius: {FENCE_RADIUS_M:.1f} m")
        print(f"Target distance: {TARGET_DISTANCE_M:.1f} m")
        print(f"Commanded north velocity: {SPEED_MPS:.2f} m/s")
        print("Fence action: REPORT ONLY")
        print(f"CSV log: {LOG_FILE}")

        input("\nKeep Gazebo visible. Press ENTER to start...")

        start = time.monotonic()
        last_gps_time = time.monotonic()
        last_print = 0.0

        fence_status = 0
        breach_count = 0
        breach_type = 0
        reason = "Maximum duration reached"

        with LOG_FILE.open("w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "timestamp_utc",
                "elapsed_seconds",
                "latitude",
                "longitude",
                "distance_from_home_m",
                "fence_breach_status",
                "fence_breach_count",
                "fence_breach_type"
            ])

            try:
                while (
                    time.monotonic() - start
                    < MAX_DURATION_SECONDS
                ):

                    send_velocity(vehicle, SPEED_MPS)
                    movement_started = True

                    msg = vehicle.recv_match(
                        type=[
                            "GLOBAL_POSITION_INT",
                            "FENCE_STATUS"
                        ],
                        blocking=True,
                        timeout=0.1
                    )

                    if msg:

                        if msg.get_type() == "GLOBAL_POSITION_INT":

                            current = (
                                msg.lat / 1e7,
                                msg.lon / 1e7
                            )

                            last_gps_time = time.monotonic()

                        elif msg.get_type() == "FENCE_STATUS":

                            fence_status = msg.breach_status
                            breach_count = msg.breach_count
                            breach_type = msg.breach_type

                    elapsed = time.monotonic() - start

                    if (
                        time.monotonic() - last_gps_time
                        > MAX_GPS_AGE_SECONDS
                    ):
                        reason = "GPS telemetry timeout"
                        break

                    travelled = distance_m(
                        HOME_LAT, HOME_LON,
                        current[0], current[1]
                    )

                    writer.writerow([
                        datetime.now(timezone.utc).isoformat(),
                        round(elapsed, 2),
                        current[0],
                        current[1],
                        round(travelled, 3),
                        fence_status,
                        breach_count,
                        breach_type
                    ])

                    file.flush()

                    if time.monotonic() - last_print >= 1:

                        print(
                            f"Distance: {travelled:.2f} m | "
                            f"Fence status: {fence_status} | "
                            f"Breach count: {breach_count}"
                        )

                        last_print = time.monotonic()

                    if fence_status != 0:
                        reason = "Native fence breach reported"
                        break

                    if travelled >= TARGET_DISTANCE_M:
                        reason = "42 m test limit reached"
                        break

                    time.sleep(SEND_INTERVAL_SECONDS)

            except KeyboardInterrupt:
                reason = "Manual abort"

            finally:
                if movement_started:
                    stop_vehicle(vehicle)

        final_distance = distance_m(
            HOME_LAT, HOME_LON,
            current[0], current[1]
        )

        print("\n--- EXPERIMENT RESULT ---")
        print("Stop reason:", reason)
        print(f"Final distance: {final_distance:.2f} m")
        print("Fence breach status:", fence_status)
        print("Fence breach count:", breach_count)
        print("Fence breach type:", breach_type)
        print("CSV log:", LOG_FILE)

    finally:
        vehicle.close()
        print("MAVLink connection closed.")


if __name__ == "__main__":
    main()
