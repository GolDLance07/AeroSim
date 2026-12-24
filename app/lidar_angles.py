import math
import time

import gz.transport as transport
from gz.msgs.laserscan_pb2 import LaserScan

TOPIC = "/aerosim/lidar/scan"

# Wall is expected around LiDAR-local -142 degrees.
ANGLE_MIN = -147
ANGLE_MAX = -137


def process_scan(msg):
    print("\n--- WALL ANGULAR RETURNS ---")

    matches = []

    for index, distance in enumerate(msg.ranges):
        if not math.isfinite(distance):
            continue

        if not msg.range_min <= distance <= msg.range_max:
            continue

        angle = math.degrees(
            msg.angle_min + index * msg.angle_step
        )

        # Normalize to [-180, 180].
        angle = ((angle + 180) % 360) - 180

        if ANGLE_MIN <= angle <= ANGLE_MAX:
            matches.append((angle, distance))

    if not matches:
        print("No valid returns in the selected angular region.")
        return

    for angle, distance in matches:
        print(f"Angle: {angle:8.3f}° | Distance: {distance:7.3f} m")

    nearest = min(matches, key=lambda item: item[1])

    print(
        f"Nearest wall-region return: "
        f"{nearest[1]:.3f} m at {nearest[0]:.3f}°"
    )


def main():
    node = transport.Node()

    if not node.subscribe(LaserScan, TOPIC, process_scan):
        raise RuntimeError(f"Could not subscribe to {TOPIC}")

    print("AeroSim Wall Angular Diagnostic")
    print(f"Monitoring angles {ANGLE_MIN}° to {ANGLE_MAX}°")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nDiagnostic stopped.")


if __name__ == "__main__":
    main()
