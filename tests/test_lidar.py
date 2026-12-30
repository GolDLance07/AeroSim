
"""Unit tests for the AeroSim LiDAR perception module."""

import math
import unittest
from types import SimpleNamespace

from app.lidar.processor import process_scan
from app.lidar.detector import detect_obstacles, DetectionStatus


def create_scan(distance=None):
    """Create a synthetic 360-beam LiDAR scan."""

    ranges = [math.inf] * 360

    # Index 180 corresponds approximately to 0 degrees (front).
    if distance is not None:
        ranges[180] = distance

    return SimpleNamespace(
        ranges=ranges,
        angle_min=-math.pi,
        angle_step=(2 * math.pi) / 360,
        range_min=0.2,
        range_max=20.0,
    )


class TestLidarProcessor(unittest.TestCase):

    def test_no_valid_returns(self):
        result = process_scan(create_scan())

        self.assertFalse(result.scan_valid)
        self.assertIsNone(result.nearest_obstacle_m)

    def test_clear_scan(self):
        result = process_scan(create_scan(5.0))

        self.assertTrue(result.scan_valid)
        self.assertEqual(result.nearest_obstacle_m, 5.0)
        self.assertFalse(result.obstacle_detected)

    def test_obstacle_detection(self):
        result = process_scan(create_scan(2.0))

        self.assertTrue(result.obstacle_detected)
        self.assertFalse(result.critical)

    def test_critical_obstacle(self):
        result = process_scan(create_scan(0.8))

        self.assertTrue(result.obstacle_detected)
        self.assertTrue(result.critical)

    def test_invalid_out_of_range_reading(self):
        result = process_scan(create_scan(25.0))

        self.assertFalse(result.scan_valid)



    def test_nan_readings_are_ignored(self):
        scan = create_scan()
        scan.ranges[180] = math.nan
        scan.ranges[181] = 2.5

        result = process_scan(scan)

        self.assertTrue(result.scan_valid)
        self.assertEqual(result.nearest_obstacle_m, 2.5)

    def test_infinity_readings_are_ignored(self):
        scan = create_scan()
        scan.ranges[180] = math.inf
        scan.ranges[181] = 4.0

        result = process_scan(scan)

        self.assertTrue(result.scan_valid)
        self.assertEqual(result.nearest_obstacle_m, 4.0)

    def test_exact_proximity_threshold(self):
        result = process_scan(create_scan(3.0))

        self.assertTrue(result.obstacle_detected)

    def test_exact_critical_threshold(self):
        result = process_scan(create_scan(1.0))

        self.assertTrue(result.critical)

    def test_stale_scan_is_rejected(self):
        result = process_scan(
            create_scan(2.0),
            scan_age_seconds=1.0,
        )

        self.assertFalse(result.scan_valid)

    def test_front_sector_detection(self):
        result = process_scan(create_scan(2.0))

        self.assertIn("front", result.sectors)
        self.assertEqual(
            result.sectors["front"].nearest_distance_m,
            2.0,
        )

    def test_missing_scan_message(self):
        result = process_scan(None)

        self.assertFalse(result.scan_valid)
        self.assertIsNone(result.nearest_obstacle_m)

    def test_missing_ranges_field(self):
        scan = SimpleNamespace(
            angle_min=-math.pi,
            angle_step=0.01,
            range_min=0.2,
            range_max=20.0,
        )

        result = process_scan(scan)

        self.assertFalse(result.scan_valid)

    def test_invalid_angle_step(self):
        scan = create_scan(2.0)
        scan.angle_step = 0.0

        result = process_scan(scan)

        self.assertFalse(result.scan_valid)

    def test_invalid_scan_still_has_all_sectors(self):
        result = process_scan(None)

        self.assertEqual(
            set(result.sectors.keys()),
            {
                "front",
                "front_left",
                "left",
                "rear",
                "right",
                "front_right",
            },
        )
class TestLidarDetector(unittest.TestCase):

    def test_invalid_scan_status(self):
        result = process_scan(create_scan())

        self.assertEqual(
            detect_obstacles(result),
            DetectionStatus.INVALID_SCAN,
        )

    def test_clear_status(self):
        result = process_scan(create_scan(5.0))

        self.assertEqual(
            detect_obstacles(result),
            DetectionStatus.CLEAR,
        )

    def test_obstacle_status(self):
        result = process_scan(create_scan(2.0))

        self.assertEqual(
            detect_obstacles(result),
            DetectionStatus.OBSTACLE,
        )

    def test_critical_status(self):
        result = process_scan(create_scan(0.8))

        self.assertEqual(
            detect_obstacles(result),
            DetectionStatus.CRITICAL,
        )


if __name__ == "__main__":
    unittest.main()
