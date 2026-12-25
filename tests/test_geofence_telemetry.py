import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app.geofence.telemetry import GPSMonitor, TelemetryError
from app.geofence.logger import log_event


def make_message(message_type, **kwargs):
    message = SimpleNamespace(**kwargs)
    message.get_type = lambda: message_type
    return message


class TestGPSMonitor(unittest.TestCase):

    def setUp(self):
        self.monitor = GPSMonitor()
        self.monitor.connection = MagicMock()
        self.monitor.connection.target_system = 1
        self.monitor.connection.target_component = 1

    def test_connect_rejects_missing_heartbeat(self):
        self.monitor.connection = None

        with patch(
            "app.geofence.telemetry.mavutil.mavlink_connection"
        ) as connection_factory:
            connection = connection_factory.return_value
            connection.wait_heartbeat.return_value = None

            with self.assertRaises(TelemetryError):
                self.monitor.connect()

    def test_home_position_rejects_missing_message(self):
        self.monitor.connection.recv_match.return_value = None

        with self.assertRaises(TelemetryError):
            self.monitor.get_home_position()

    def test_home_position_is_converted_correctly(self):
        self.monitor.connection.recv_match.return_value = (
            SimpleNamespace(
                latitude=-353632621,
                longitude=1491652374,
                altitude=584000,
            )
        )

        home = self.monitor.get_home_position()

        self.assertAlmostEqual(home["latitude"], -35.3632621)
        self.assertAlmostEqual(home["longitude"], 149.1652374)
        self.assertAlmostEqual(home["altitude_m"], 584.0)

    def test_get_position_rejects_insufficient_gps_fix(self):
        self.monitor.connection.recv_match.side_effect = [
            make_message("GPS_RAW_INT", fix_type=2),
            make_message(
                "GLOBAL_POSITION_INT",
                lat=-353632621,
                lon=1491652374,
                relative_alt=5000,
            ),
        ]

        with self.assertRaises(TelemetryError):
            self.monitor.get_position()

    def test_get_position_rejects_missing_position(self):
        self.monitor.connection.recv_match.side_effect = [
            make_message("GPS_RAW_INT", fix_type=3),
            None,
        ]

        with self.assertRaises(TelemetryError):
            self.monitor.get_position()

    def test_get_position_rejects_stale_position(self):
        self.monitor.connection.recv_match.side_effect = [
            make_message("GPS_RAW_INT", fix_type=3),
            make_message(
                "GLOBAL_POSITION_INT",
                lat=-353632621,
                lon=1491652374,
                relative_alt=5000,
            ),
        ]

        # Simulate a position that is 3 seconds old.
        with patch(
            "app.geofence.telemetry.time.monotonic",
            side_effect=[0, 0, 0, 0, 0, 0, 3],
        ):
            with self.assertRaises(TelemetryError):
                self.monitor.get_position()

    def test_get_position_returns_valid_data(self):
        self.monitor.connection.recv_match.side_effect = [
            make_message("GPS_RAW_INT", fix_type=3),
            make_message(
                "GLOBAL_POSITION_INT",
                lat=-353632621,
                lon=1491652374,
                relative_alt=5000,
            ),
        ]

        position = self.monitor.get_position()

        self.assertAlmostEqual(position["latitude"], -35.3632621)
        self.assertAlmostEqual(position["longitude"], 149.1652374)
        self.assertAlmostEqual(position["altitude_m"], 5.0)
        self.assertEqual(position["gps_fix_type"], 3)

    def test_close_releases_connection(self):
        connection = self.monitor.connection

        self.monitor.close()

        connection.close.assert_called_once()
        self.assertIsNone(self.monitor.connection)

    def test_close_without_connection(self):
        self.monitor.connection = None
        self.monitor.close()
        self.assertIsNone(self.monitor.connection)


class TestGeofenceLogger(unittest.TestCase):

    def test_log_event_writes_jsonl(self):
        with tempfile.TemporaryDirectory() as directory:
            log_dir = Path(directory)
            log_file = log_dir / "events.jsonl"

            with patch("app.geofence.logger.LOG_DIR", log_dir), \
                 patch("app.geofence.logger.LOG_FILE", log_file):

                event = log_event(
                    "APPROACHING",
                    37.12345,
                    -35.3630,
                    149.1652,
                )

                self.assertTrue(log_file.exists())

                with log_file.open(encoding="utf-8") as file:
                    stored = json.loads(file.readline())

                self.assertEqual(stored["state"], "APPROACHING")
                self.assertEqual(stored["distance_m"], 37.123)
                self.assertEqual(event["state"], "APPROACHING")
                self.assertIn("timestamp", stored)

    def test_log_event_appends_multiple_events(self):
        with tempfile.TemporaryDirectory() as directory:
            log_dir = Path(directory)
            log_file = log_dir / "events.jsonl"

            with patch("app.geofence.logger.LOG_DIR", log_dir), \
                 patch("app.geofence.logger.LOG_FILE", log_file):

                log_event("INSIDE", 20, -35.36, 149.16)
                log_event("APPROACHING", 37, -35.36, 149.16)

                with log_file.open(encoding="utf-8") as file:
                    events = [json.loads(line) for line in file]

                self.assertEqual(len(events), 2)
                self.assertEqual(events[0]["state"], "INSIDE")
                self.assertEqual(events[1]["state"], "APPROACHING")


if __name__ == "__main__":
    unittest.main()
