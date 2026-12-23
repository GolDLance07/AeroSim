
import math
import time

import gz.transport as transport
from gz.msgs.laserscan_pb2 import LaserScan

TOPIC = "/aerosim/lidar/scan"

# Four non-overlapping 90-degree sectors.
# Angles are measured relative to the LiDAR sensor frame.
SECTORS = {
    "Front": (-45, 45),
    "Left": (45, 135),
    "Rear": (135, 180),
    "Right": (-135, -45),
}


def process_scan(msg):
    sector_readings = {name: [] for name in SECTORS}

    for index, distance in enumerate(msg.ranges):
        if not math.isfinite(distance):
            continue

        if not msg.range_min <= distance <= msg.range_max:
            continue

        angle = math.degrees(
            msg.angle_min + index * msg.angle_step
        )

        # Normalize angle to the range [-180, 180].
        angle = ((angle + 180) % 360) - 180

        # Assign the rear sector, including both sides
        # of the -180/+180 degree boundary.
        if angle >= 135 or angle < -135:
            sector_readings["Rear"].append(distance)
            continue

        for name, (start, end) in SECTORS.items():
            if name == "Rear":
                continue

            if start <= angle < end:
                sector_readings[name].append(distance)
                break

    output = []

    for name, readings in sector_readings.items():
        if readings:
            nearest = min(readings)
            output.append(
                f"{name}: {nearest:.2f} m "
                f"({len(readings)} returns)"
            )
        else:
            output.append(f"{name}: No return")

    total_valid = sum(len(v) for v in sector_readings.values())

    print(
        " | ".join(output)
        + f" | Total: {total_valid}/360",
        flush=True
    )


def main():
    node = transport.Node()

    if not node.subscribe(LaserScan, TOPIC, process_scan):
        raise RuntimeError(
            f"Failed to subscribe to {TOPIC}"
        )

    print("AeroSim LiDAR Validation Started.")
    print(f"Listening on {TOPIC}")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nValidation stopped.")


if __name__ == "__main__":
    main()

