
import math
from gz.transport import Node
from gz.msgs.laserscan_pb2 import LaserScan


TOPIC = "/aerosim/lidar/scan"


def process_scan(msg):
    """Process one incoming 360-degree LiDAR scan."""

    valid_readings = []

    for index, distance in enumerate(msg.ranges):
        if math.isfinite(distance) and msg.range_min <= distance <= msg.range_max:
            angle = msg.angle_min + index * msg.angle_step

            valid_readings.append({
                "distance": distance,
                "angle": math.degrees(angle)
            })

    if not valid_readings:
        print("No obstacles detected within range.")
        return

    nearest = min(valid_readings, key=lambda item: item["distance"])

    print(
        f"Nearest obstacle: {nearest['distance']:.2f} m | "
        f"Direction: {nearest['angle']:.1f}° | "
        f"Valid returns: {len(valid_readings)}/{len(msg.ranges)}"
    )


def main():
    node = Node()

    if not node.subscribe(LaserScan, TOPIC, process_scan):
        print(f"Failed to subscribe to {TOPIC}")
        return

    print(f"AeroSim LiDAR Processor started.")
    print(f"Listening on: {TOPIC}")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            import time
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nLiDAR processor stopped.")


if __name__ == "__main__":
    main()
