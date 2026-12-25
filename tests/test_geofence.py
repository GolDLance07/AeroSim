import unittest

from app.geofence.monitor import (
    calculate_distance,
    classify_position,
    evaluate_position,
)


class TestGeofence(unittest.TestCase):

    def test_same_coordinates(self):
        distance = calculate_distance(23.0, 77.0, 23.0, 77.0)
        self.assertAlmostEqual(distance, 0.0, places=3)

    def test_inside_boundary(self):
        self.assertEqual(classify_position(20), "INSIDE")

    def test_approaching_boundary(self):
        self.assertEqual(classify_position(37), "APPROACHING")

    def test_boundary_breach(self):
        self.assertEqual(classify_position(45), "BREACH")

    def test_evaluate_position(self):
        result = evaluate_position(23.0, 77.0, 23.0, 77.0)
        self.assertEqual(result["state"], "INSIDE")
        self.assertAlmostEqual(result["distance_m"], 0.0, places=3)

    def test_warning_boundary_exactly_35m(self):
        self.assertEqual(classify_position(35.0), "APPROACHING")

    def test_warning_boundary_below_35m(self):
        self.assertEqual(classify_position(34.99), "INSIDE")

    def test_breach_boundary_exactly_40m(self):
        self.assertEqual(classify_position(40.0), "BREACH")

    def test_just_below_breach_boundary(self):
        self.assertEqual(classify_position(39.99), "APPROACHING")

    def test_above_breach_boundary(self):
        self.assertEqual(classify_position(40.01), "BREACH")
if __name__ == "__main__":
    unittest.main()
