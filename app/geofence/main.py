
"""Main runtime for AeroSim geofence monitoring."""

import time

from app.geofence.config import MONITOR_INTERVAL_SECONDS
from app.geofence.logger import log_event
from app.geofence.monitor import evaluate_position
from app.geofence.telemetry import GPSMonitor, TelemetryError


def run():
    telemetry = GPSMonitor()
    previous_state = None

    try:
        telemetry.connect()

        # Use ArduPilot's actual home position as the geofence centre.
        home = telemetry.get_home_position()

        home_lat = home["latitude"]
        home_lon = home["longitude"]

        print("\nAeroSim Geofence Monitor started.")
        print(
            f"ArduPilot home position: "
            f"{home_lat:.7f}, {home_lon:.7f}"
        )
        print("Waiting for GPS telemetry...\n")

        while True:
            try:
                position = telemetry.get_position()

                latitude = position["latitude"]
                longitude = position["longitude"]

                result = evaluate_position(
                    home_lat,
                    home_lon,
                    latitude,
                    longitude,
                )

                state = result["state"]
                distance = result["distance_m"]

                print(
                    f"\rState: {state:<10} | "
                    f"Distance: {distance:7.2f} m | "
                    f"GPS: {latitude:.7f}, {longitude:.7f}",
                    end="",
                    flush=True,
                )

                # Record only state transitions.
                if state != previous_state:
                    print()

                    event = log_event(
                        state,
                        distance,
                        latitude,
                        longitude,
                    )

                    print(
                        f"[EVENT] {event['state']} "
                        f"at {event['distance_m']:.2f} m"
                    )

                    previous_state = state

            except TelemetryError as error:
                print(f"\n[TELEMETRY WARNING] {error}")

            time.sleep(MONITOR_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nStopping geofence monitor...")

    except TelemetryError as error:
        print(f"\n[GEOfENCE ERROR] {error}")

    finally:
        telemetry.close()
        print("Geofence monitor stopped.")


if __name__ == "__main__":
    run()
