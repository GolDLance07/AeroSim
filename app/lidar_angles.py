
import math
import time

import gz.transport as transport
from gz.msgs.laserscan_pb2 import LaserScan

TOPIC = "/aerosim/lidar/scan"


def process_scan(msg):
    print("\n--- LiDAR ANGULAR RETURNS ---")

    valid = []

    for index, distance in enumerate(msg.ranges):
        if not math.isfinite(distance):
            continue

        if not msg.range_min <= distance <= msg.range_max:
            continue

        angle = math.degrees(
            msg.angle_min + index * msg.angle_step
        )

        valid.append((angle, distance))

    print(f"Valid returns: {len(valid)}/{len(msg.ranges)}")

    # Print every third valid reading to keep output readable.
    for angle, distance in valid[::3]:
        print(f"Angle: {angle:7.2f}° | Distance: {distance:6.2f} m")

    if valid:
        nearest = min(valid, key=lambda item: item[1])
        print(
            f"\nNearest: {nearest[1]:.2f} m "
            f"at {nearest[0]:.2f}°"
        )


def main():
    node = transport.Node()

    if not node.subscribe(LaserScan, TOPIC, process_scan):
        raise RuntimeError(f"Could not subscribe to {TOPIC}")

    print("AeroSim LiDAR Angular Diagnostic")
    print("Waiting for scans... Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nDiagnostic stopped.")


if __name__ == "__main__":
    main()
