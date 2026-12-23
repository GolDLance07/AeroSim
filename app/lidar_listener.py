import time
import math

import gz.transport as transport
from gz.msgs.laserscan_pb2 import LaserScan

TOPIC = "/aerosim/lidar/scan"

def on_scan(msg):
    ranges = list(msg.ranges)
    valid = [r for r in ranges if math.isfinite(r)]

    print(
        f"\rBeams: {len(ranges)} | "
        f"Valid: {len(valid)} | "
        f"Nearest: {min(valid):.2f} m" if valid else
        f"\rBeams: {len(ranges)} | Valid: 0 | No obstacle returns",
        end="",
        flush=True
    )

node = transport.Node()

if not node.subscribe(LaserScan, TOPIC, on_scan):
    raise RuntimeError(f"Failed to subscribe to {TOPIC}")

print(f"Listening to {TOPIC} — press Ctrl+C to stop.")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nLiDAR listener stopped.")
