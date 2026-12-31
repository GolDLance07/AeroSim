import unittest

from app.safety.models import (
    GeofenceInput,
    GeofenceState,
    LidarInput,
    ObstacleState,
    SafetyStatus,
    SafetyConfig,
)
from app.safety.decision_engine import decide_safety, geofence_input_from_result


def valid_geofence(state=GeofenceState.INSIDE):
    return GeofenceInput(state=state, gps_valid=True)


def valid_lidar(distance=None, detected=False, age=0.1):
    return LidarInput(
        nearest_obstacle_m=distance,
        obstacle_detected=detected,
        scan_valid=True,
        scan_age_seconds=age,
    )


class TestSafetyDecision(unittest.TestCase):

    def test_normal_conditions(self):
        result = decide_safety(valid_geofence(), valid_lidar())
        self.assertEqual(result.overall_status, SafetyStatus.NORMAL)

    def test_geofence_warning(self):
        result = decide_safety(
            valid_geofence(GeofenceState.APPROACHING), valid_lidar()
        )
        self.assertEqual(result.overall_status, SafetyStatus.GEOFENCE_WARNING)

    def test_geofence_breach(self):
        result = decide_safety(
            valid_geofence(GeofenceState.BREACH), valid_lidar()
        )
        self.assertEqual(result.overall_status, SafetyStatus.GEOFENCE_BREACH)

    def test_obstacle_warning(self):
        result = decide_safety(
            valid_geofence(), valid_lidar(distance=3.0, detected=True)
        )
        self.assertEqual(result.overall_status, SafetyStatus.OBSTACLE_WARNING)

    def test_obstacle_critical(self):
        result = decide_safety(
            valid_geofence(), valid_lidar(distance=1.0, detected=True)
        )
        self.assertEqual(result.overall_status, SafetyStatus.OBSTACLE_CRITICAL)

    def test_multiple_hazards(self):
        result = decide_safety(
            valid_geofence(GeofenceState.BREACH),
            valid_lidar(distance=1.0, detected=True),
        )
        self.assertEqual(result.overall_status, SafetyStatus.MULTIPLE_HAZARDS)

    def test_invalid_gps(self):
        result = decide_safety(
            GeofenceInput(GeofenceState.INSIDE, gps_valid=False),
            valid_lidar(),
        )
        self.assertEqual(result.geofence_state, GeofenceState.UNKNOWN)
        self.assertEqual(result.overall_status, SafetyStatus.SENSOR_DEGRADED)

    def test_invalid_lidar(self):
        lidar = LidarInput(None, False, False, 0.1)
        result = decide_safety(valid_geofence(), lidar)
        self.assertEqual(result.obstacle_state, ObstacleState.UNKNOWN)
        self.assertEqual(result.overall_status, SafetyStatus.SENSOR_DEGRADED)

    def test_missing_geofence(self):
        result = decide_safety(None, valid_lidar())
        self.assertEqual(result.geofence_state, GeofenceState.UNKNOWN)

    def test_missing_lidar(self):
        result = decide_safety(valid_geofence(), None)
        self.assertEqual(result.obstacle_state, ObstacleState.UNKNOWN)

    def test_stale_lidar(self):
        result = decide_safety(valid_geofence(), valid_lidar(age=5.0))
        self.assertEqual(result.obstacle_state, ObstacleState.UNKNOWN)

    def test_invalid_obstacle_distance(self):
        result = decide_safety(
            valid_geofence(), valid_lidar(distance=-1.0, detected=True)
        )
        self.assertEqual(result.obstacle_state, ObstacleState.UNKNOWN)

    def test_custom_threshold(self):
        from app.safety.models import SafetyConfig

        config = SafetyConfig(obstacle_warning_distance_m=10.0)
        result = decide_safety(
            valid_geofence(),
            valid_lidar(distance=8.0, detected=True),
            config,
        )
        self.assertEqual(result.obstacle_state, ObstacleState.WARNING)

    def test_reasons_are_provided(self):
        result = decide_safety(
            valid_geofence(GeofenceState.BREACH), valid_lidar()
        )
        self.assertTrue(result.reasons)


    def test_geofence_adapter_accepts_existing_output(self):
        result = {"distance_m": 0.0, "state": "INSIDE"}
        data = geofence_input_from_result(result, gps_valid=True)
        self.assertEqual(data.state, GeofenceState.INSIDE)
        self.assertTrue(data.gps_valid)
        self.assertEqual(data.distance_m, 0.0)

    def test_geofence_adapter_rejects_invalid_gps(self):
        result = {"distance_m": 0.0, "state": "INSIDE"}
        data = geofence_input_from_result(result, gps_valid=False)
        self.assertEqual(data.state, GeofenceState.UNKNOWN)
        self.assertFalse(data.gps_valid)

    def test_geofence_adapter_rejects_invalid_result(self):
        data = geofence_input_from_result(
            {"distance_m": -1.0, "state": "INSIDE"}, gps_valid=True
        )
        self.assertEqual(data.state, GeofenceState.UNKNOWN)

    def test_geofence_adapter_rejects_unknown_state(self):
        data = geofence_input_from_result(
            {"distance_m": 2.0, "state": "UNRECOGNIZED"}, gps_valid=True
        )
        self.assertEqual(data.state, GeofenceState.UNKNOWN)

    def test_config_rejects_non_finite_threshold(self):
        with self.assertRaises(ValueError):
            SafetyConfig(obstacle_warning_distance_m=float("nan"))

    def test_config_rejects_infinite_threshold(self):
        with self.assertRaises(ValueError):
            SafetyConfig(max_lidar_age_seconds=float("inf"))


if __name__ == "__main__":
    unittest.main()
