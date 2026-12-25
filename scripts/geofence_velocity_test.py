
import math
import time

from pymavlink import mavutil


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

CONNECTION = "udpin:127.0.0.1:14550"

# Home coordinates verified from the current SITL session.
# If SITL is restarted or home is changed, update these.
HOME_LAT = -35.3632621
HOME_LON = 149.1652374

SPEED = 0.5
STOP_DISTANCE = 30.0
MAX_DURATION = 75
SEND_INTERVAL = 0.2

INITIAL_POSITION_LIMIT = 5.0


# --------------------------------------------------
# DISTANCE CALCULATION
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
# MAVLINK VELOCITY CONTROL
# --------------------------------------------------

def send_velocity(vehicle, north):
    vehicle.mav.set_position_target_local_ned_send(
        int(time.monotonic() * 1000) & 0xFFFFFFFF,
        vehicle.target_system,
        vehicle.target_component,
        mavutil.mavlink.MAV_FRAME_LOCAL_NED,
        0x0DC7,
        0, 0, 0,
        north, 0, 0,
        0, 0, 0,
        0, 0
    )


def stop_vehicle(vehicle):
    print("\nSending zero-velocity setpoints...")

    for _ in range(20):
        send_velocity(vehicle, 0.0)
        time.sleep(SEND_INTERVAL)


# --------------------------------------------------
# MAIN EXPERIMENT
# --------------------------------------------------

def main():

    vehicle = mavutil.mavlink_connection(CONNECTION)
    movement_started = False

    try:

        # 1. CONNECT TO SITL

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

        # 2. REQUEST TELEMETRY

        vehicle.mav.request_data_stream_send(
            vehicle.target_system,
            vehicle.target_component,
            mavutil.mavlink.MAV_DATA_STREAM_ALL,
            10,
            1
        )

        # 3. READ CURRENT GPS POSITION

        print("Reading current GPS position...")

        position = vehicle.recv_match(
            type="GLOBAL_POSITION_INT",
            blocking=True,
            timeout=10
        )

        if position is None:
            raise RuntimeError(
                "No GLOBAL_POSITION_INT received from SITL."
            )

        home = (HOME_LAT, HOME_LON)

        current = (
            position.lat / 1e7,
            position.lon / 1e7
        )

        initial_distance = distance_m(
            *home,
            *current
        )

        print(f"Home:    {home[0]:.7f}, {home[1]:.7f}")
        print(f"Current: {current[0]:.7f}, {current[1]:.7f}")
        print(f"Initial distance: {initial_distance:.2f} m")

        if initial_distance >= INITIAL_POSITION_LIMIT:
            raise RuntimeError(
                "Vehicle is not sufficiently close to home. "
                "Aborting movement test."
            )

        # 4. EXPERIMENT CONFIGURATION

        print("\n--- GEOFENCE APPROACH TEST ---")
        print(f"Target distance: {STOP_DISTANCE:.1f} m")
        print(f"Direction: North")
        print(f"Commanded speed: {SPEED:.1f} m/s")
        print(f"Maximum duration: {MAX_DURATION} seconds")
        print("Native fence action should remain report-only.")

        input("\nPress ENTER to start the approach...")

        # 5. CONTROLLED MOVEMENT

        start = time.monotonic()
        last_gps_time = time.monotonic()
        last_print = 0

        fence_status = 0
        reason = "Maximum duration reached"

        try:

            while time.monotonic() - start < MAX_DURATION:

                send_velocity(vehicle, SPEED)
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

                # GPS timeout protection

                if time.monotonic() - last_gps_time > 2:

                    reason = "GPS telemetry timeout"
                    break

                travelled = distance_m(
                    *home,
                    *current
                )

                # Periodic experiment output

                if time.monotonic() - last_print >= 1:

                    print(
                        f"Distance: {travelled:.2f} m | "
                        f"Fence status: {fence_status}"
                    )

                    last_print = time.monotonic()

                # Native fence breach detection

                if fence_status != 0:

                    reason = "Native fence breach reported"
                    break

                # Approach target

                if travelled >= STOP_DISTANCE:

                    reason = "30 m approach target reached"
                    break

                time.sleep(SEND_INTERVAL)

        except KeyboardInterrupt:

            reason = "Manual abort"

        finally:

            if movement_started:
                stop_vehicle(vehicle)

        # 6. EXPERIMENT RESULTS

        final_distance = distance_m(
            *home,
            *current
        )

        print("\n--- EXPERIMENT RESULT ---")
        print("Stop reason:", reason)
        print(f"Initial distance: {initial_distance:.2f} m")
        print(f"Final distance: {final_distance:.2f} m")
        print("Fence breach status:", fence_status)

    finally:

        vehicle.close()
        print("\nMAVLink connection closed.")


if __name__ == "__main__":
    main()

