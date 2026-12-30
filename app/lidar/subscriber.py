
"""Gazebo subscriber for the AeroSim LiDAR perception module."""

import time

import gz.transport as transport
from gz.msgs.laserscan_pb2 import LaserScan

from app.lidar.config import TOPIC, MAX_SCAN_AGE_SECONDS
from app.lidar.processor import process_scan
from app.lidar.detector import detect_obstacles


last_scan_time = None


def on_scan(msg):
    """Receive and process a Gazebo LiDAR scan."""

    global last_scan_time

    last_scan_time = time.monotonic()

    try:
        result = process_scan(msg, scan_age_seconds=0.0)
        status = detect_obstacles(result)

        if not result.scan_valid:
            print(
                "\rLiDAR scan invalid or contains no valid returns.",
                end="",
                flush=True,
            )
            return

        nearest = result.nearest_obstacle_m

        print(
            f"\rStatus: {status.value} | "
            f"Nearest: {nearest:.2f} m | "
            f"Valid returns: {result.valid_returns}/"
            f"{result.total_returns}",
            end="",
            flush=True,
        )

    except (AttributeError, TypeError, ValueError) as error:
        print(f"\nCould not process LiDAR scan: {error}")


def main():
    """Start the Gazebo LiDAR subscriber."""

    node = transport.Node()

    if not node.subscribe(LaserScan, TOPIC, on_scan):
        raise RuntimeError(f"Failed to subscribe to {TOPIC}")

    print(f"Listening to {TOPIC} — press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(0.1)

            if last_scan_time is not None:
                age = time.monotonic() - last_scan_time

                if age > MAX_SCAN_AGE_SECONDS:
                    print(
                        "\rLiDAR scan is stale or no new data received.",
                        end="",
                        flush=True,
                    )

    except KeyboardInterrupt:
        print("\nLiDAR subscriber stopped.")


if __name__ == "__main__":
    main()
