import math
import time
import statistics

from gz.transport import Node
from gz.msgs.laserscan_pb2 import LaserScan

TOPIC = "/aerosim/lidar/scan"
TARGET_SCANS = 10

results = []


def process_scan(msg):
    if len(results) >= TARGET_SCANS:
        return

    valid = [
        distance
        for distance in msg.ranges
        if math.isfinite(distance)
        and msg.range_min <= distance <= msg.range_max
    ]

    if valid:
        results.append({
            "nearest": min(valid),
            "valid": len(valid),
        })

        print(
            f"Scan {len(results):02d}/{TARGET_SCANS} | "
            f"Nearest: {min(valid):.3f} m | "
            f"Valid returns: {len(valid)}/360",
            flush=True,
        )


def main():
    node = Node()

    if not node.subscribe(LaserScan, TOPIC, process_scan):
        raise RuntimeError(f"Could not subscribe to {TOPIC}")

    print("Collecting 10 consecutive stationary LiDAR scans...")

    try:
        while len(results) < TARGET_SCANS:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nCollection interrupted.")

    if not results:
        print("No valid scans collected.")
        return

    distances = [item["nearest"] for item in results]
    counts = [item["valid"] for item in results]

    print("\n--- REPEATABILITY RESULTS ---")
    print(f"Scans collected: {len(results)}")
    print(f"Mean nearest distance: {statistics.mean(distances):.4f} m")
    print(f"Minimum distance: {min(distances):.4f} m")
    print(f"Maximum distance: {max(distances):.4f} m")
    print(f"Distance standard deviation: {statistics.pstdev(distances):.4f} m")
    print(f"Mean valid returns: {statistics.mean(counts):.1f}/360")


if __name__ == "__main__":
    main()
