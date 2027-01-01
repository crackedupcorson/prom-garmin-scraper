import json
import os
import tempfile
import unittest
import pandas as pd
from unittest.mock import Mock, mock_open, patch
from garmin.intervals import Intervals
import garmin.utils as utils


class TestIntervals(unittest.TestCase):

    def setUp(self):
        self.environment = patch.dict(os.environ, {
            "INTERVALS_BASE_URL": "https://intervals.example",
            "INTERVALS_API_KEY": "test-api-key",
            "GARTH_FOLDER": "/tmp/test-garth",
        })
        self.environment.start()
        self.addCleanup(self.environment.stop)

        self.make_request_patcher = patch("garmin.intervals.utils.make_request")
        self.mock_make_request = self.make_request_patcher.start()
        self.addCleanup(self.make_request_patcher.stop)

    def make_intervals(self, athlete_case):
        response = Mock()
        response.json.return_value = self.mock_athlete_fields(athlete_case)
        self.mock_make_request.return_value = response
        return Intervals()

    def test_get_valid_ftp(self):
        intervals = self.make_intervals("valid")
        self.assertEqual(intervals.ftp, 170)
        self.mock_make_request.assert_called_with(
            "get",
            "https://intervals.example/api/v1/athlete/0",
            "test-api-key",
        )

    def test_get_athlete_fields_no_sport_settings(self):
        intervals = self.make_intervals("no_sport_settings")
        self.assertEqual(intervals.ftp, 218)

    def test_get_athlete_fields_no_mmp_model(self):
        intervals = self.make_intervals("no_mmp_model")
        self.assertEqual(intervals.ftp, 218)

    def test_get_athlete_fields_no_ftp_in_mmp_model(self):
        intervals = self.make_intervals("no_ftp_in_mmp_model")
        self.assertEqual(intervals.ftp, 218)

    def test_get_activities_in_last_x_weeks(self):
        test_weeks = 4
        date = utils.get_date_from_weeks(test_weeks)

        athlete_response = Mock()
        athlete_response.json.return_value = self.mock_athlete_fields("valid")
        activities_response = self.mock_activities_response("valid")

        def mock_request(method, url, api_key):
            if url == "https://intervals.example/api/v1/athlete/0":
                return athlete_response
            if url == f"https://intervals.example/api/v1/athlete/0/activities?oldest={date}":
                return activities_response
            self.fail(f"Unexpected request: {method} {url}")

        self.mock_make_request.side_effect = mock_request

        intervals = Intervals()
        activities = intervals.get_activities_in_last_x_weeks(test_weeks)
        assert len(activities) == 2

    def test_get_no_activities_in_last_x_weeks(self):
        test_weeks = 4
        date = utils.get_date_from_weeks(test_weeks)

        athlete_response = Mock()
        athlete_response.json.return_value = self.mock_athlete_fields("valid")
        activities_response = self.mock_activities_response("no_activities")

        def mock_request(method, url, api_key):
            if url == "https://intervals.example/api/v1/athlete/0":
                return athlete_response
            if url == f"https://intervals.example/api/v1/athlete/0/activities?oldest={date}":
                return activities_response
            self.fail(f"Unexpected request: {method} {url}")

        self.mock_make_request.side_effect = mock_request

        intervals = Intervals()
        activities = intervals.get_activities_in_last_x_weeks(test_weeks)
        assert len(activities) == 0
    
    def test_get_activity_ids(self):
        intervals = Intervals()
        activities = [
            {"id": 12345, "startTimeLocal": "2023-01-01T10:00:00Z"},
            {"id": 67890, "startTimeLocal": "2023-01-02T10:00:00Z"},
        ]
        ids = intervals.get_activity_ids(activities)
        assert len(ids) == 2

    def test_get_activity_ids_empty(self):
        intervals = Intervals()
        activities = []
        ids = intervals.get_activity_ids(activities)
        assert len(ids) == 0
    

    def test_get_activities_csv_valid(self):
       intervals = self.make_intervals("valid")
       expected = b"id,start_date\n12345,2023-01-01\n"
       self.mock_make_request.return_value.content = expected

       activities = intervals.get_activities()
       self.assertEqual(activities, expected)
       self.mock_make_request.assert_called_with(
        "get",
        "https://intervals.example/api/v1/athlete/0/activities.csv",
        "test-api-key",
        )
       
    def test_get_activities_csv_no_content(self):
        intervals = self.make_intervals("valid")
        self.mock_make_request.return_value.content = None


        activities = intervals.get_activities()
        self.assertEqual(activities, None)
        

    def test_get_activity_metadata(self):
        intervals = self.make_intervals("valid")
        activity_id = 12345
        expected = b"{\"start_date_local\": \"2023-01-01T10:00:00\"}"
        self.mock_make_request.return_value.text = expected
        
        metadata = intervals.get_activity_metadata(activity_id)
        assert len(metadata) == 2
        assert metadata["start_date_local"] == "2023-01-01T10:00:00"


    def test_get_activity_metadata_no_content(self):
        intervals = self.make_intervals("valid")
        activity_id = 12345
        self.mock_make_request.return_value.text = None
        
        metadata = intervals.get_activity_metadata(activity_id)
        assert len(metadata) == 0

    @unittest.skip("TODO: get_latest_activity implementation")
    def test_get_latest_activity_parses_header_and_first_row(self):
        intervals = Intervals()
        with patch("garmin.intervals.open", mock_open(read_data="id,start_date\n12345,2023-01-01\n")) as mock_file:
            intervals.garth_folder = "/tmp/test-garth"
            activity = intervals.get_latest_activity()
            mock_file.assert_called_once_with("/tmp/test-garth/activities.csv", "r", encoding="utf-8")
            self.assertEqual(activity["id"], 12345)
            self.assertEqual(activity["start_date"], "2023-01-01")

    @unittest.skip("TODO: get_latest_activity implementation")
    def test_get_latest_activity_handles_empty_or_malformed_csv(self):
        intervals = Intervals()
        with patch("garmin.intervals.open", mock_open(read_data="")):
            intervals.garth_folder = "/tmp/test-garth"
            activity = intervals.get_latest_activity()
            self.assertIsNone(activity)

        with patch("garmin.intervals.open", mock_open(read_data="id,start_date\n")):
            intervals.garth_folder = "/tmp/test-garth"
            activity = intervals.get_latest_activity()
            self.assertIsNone(activity)

    @unittest.skip("TODO: found_new_activity implementation")
    def test_found_new_activity_creates_csv_on_first_fetch(self):
        intervals = Intervals()
        with patch("garmin.intervals.open", mock_open()) as mock_file:
            intervals.garth_folder = "/tmp/test-garth"
            intervals.last_activity_id = None
            intervals.found_new_activity(12345)
            mock_file.assert_called_once_with("/tmp/test-garth/activities.csv", "w", newline="", encoding="utf-8")

    @unittest.skip("TODO: found_new_activity implementation")
    def test_found_new_activity_detects_changed_row_count(self):
        intervals = Intervals()
        with patch("garmin.intervals.open", mock_open(read_data="id,start_date\n12345,2023-01-01\n")) as mock_file:
            intervals.garth_folder = "/tmp/test-garth"
            intervals.last_activity_id = 12345
            intervals.found_new_activity(67890)
            handle = mock_file()
            handle.write.assert_called_once_with("67890,2023-01-02\n")

    @unittest.skip("TODO: found_new_activity implementation")
    def test_found_new_activity_handles_utf8_and_utf8_sig(self):
        intervals = Intervals()
        with patch("garmin.intervals.open", mock_open(read_data="\ufeffid,start_date\n12345,2023-01-01\n")) as mock_file:
            intervals.garth_folder = "/tmp/test-garth"
            intervals.last_activity_id = None
            intervals.found_new_activity(12345)
            mock_file.assert_called_once_with("/tmp/test-garth/activities.csv", "w", newline="", encoding="utf-8")

    @unittest.skip("TODO: found_new_activity implementation")
    def test_found_new_activity_avoids_partial_write_on_failure(self):
        intervals = Intervals()
        with patch("garmin.intervals.open", mock_open()) as mock_file:
            intervals.garth_folder = "/tmp/test-garth"
            intervals.last_activity_id = None
            intervals.found_new_activity(12345)
            handle = mock_file()
            handle.write.side_effect = Exception("Mocked exception")
            with self.assertRaises(Exception):
                intervals.found_new_activity(67890)
            handle.write.assert_called_once_with("12345,2023-01-01\n")

    def test_get_activity_streams_fetches_and_persists_expected_data(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            intervals = self.make_intervals("valid")
            intervals.garth_folder = temp_dir

            metadata_response = Mock()
            metadata_response.text = json.dumps({
                "type": "Ride",
                "start_date_local": "2023-01-01T10:00:00",
            })
            streams_response = Mock()
            streams_response.content = b"time,watts,cadence\n0,100,80\n"

            def mock_request(method, url, api_key):
                if url == "https://intervals.example/api/v1/activity/12345":
                    return metadata_response
                if url == "https://intervals.example/api/v1/activity/12345/streams.csv":
                    return streams_response
                self.fail(f"Unexpected request: {method} {url}")

            self.mock_make_request.side_effect = mock_request

            filepath, metadata = intervals.get_activity_streams(12345)

            self.assertEqual(filepath, os.path.join(temp_dir, "activity.csv"))
            self.assertEqual(metadata["activity_date"], "2023-01-01")
            with open(filepath, "r", encoding="utf-8") as activity_file:
                self.assertEqual(activity_file.read(), "time,watts,cadence\n0,100,80\n")

    def test_get_activity_streams_handles_missing_or_empty_streams(self):
        intervals = self.make_intervals("valid")

        metadata_response = Mock()
        metadata_response.text = json.dumps({
            "type": "Run",
            "start_date_local": "2023-01-02T10:00:00",
        })
        streams_response = Mock()
        streams_response.content = None

        def mock_request(method, url, api_key):
            if url == "https://intervals.example/api/v1/activity/67890":
                return metadata_response
            if url == "https://intervals.example/api/v1/activity/67890/streams.csv":
                return streams_response
            self.fail(f"Unexpected request: {method} {url}")

        self.mock_make_request.side_effect = mock_request

        filepath, metadata = intervals.get_activity_streams(67890)

        self.assertEqual(filepath, "")
        self.assertEqual(metadata["type"], "Run")

    def test_parse_activity_dispatches_by_activity_type(self):
        intervals = self.make_intervals("valid")

        with tempfile.TemporaryDirectory() as temp_dir:
            ride_path = os.path.join(temp_dir, "ride.csv")
            pd.DataFrame({"time": [0, 60], "watts": [100, 200], "cadence": [80, 90]}).to_csv(ride_path, index=False)
            run_path = os.path.join(temp_dir, "run.csv")
            pd.DataFrame({"time": [0, 60], "heartrate": [130, 140]}).to_csv(run_path, index=False)
            strength_path = os.path.join(temp_dir, "strength.csv")
            pd.DataFrame({"time": [0, 60], "heartrate": [100, 110]}).to_csv(strength_path, index=False)

            base_metadata = {
                "activity_date": "2023-01-01",
                "average_heartrate": 135,
                "max_heartrate": 150,
                "icu_hr_zone_times": {"Z1": 60},
            }

            with patch.object(intervals, "compute_bike_metrics", return_value={"avg_power": 150}) as bike:
                ride_metadata = {**base_metadata, "type": "Ride"}
                ride_metrics = intervals.parse_activity(ride_path, ride_metadata)
                bike.assert_called_once()
                self.assertEqual(ride_metrics["avg_power"], 150)

            with patch.object(intervals, "compute_running_metrics", return_value={"avg_heartrate": 135}) as running:
                run_metadata = {**base_metadata, "type": "Run"}
                run_metrics = intervals.parse_activity(run_path, run_metadata)
                running.assert_called_once()
                self.assertEqual(run_metrics["avg_heartrate"], 135)

            with patch.object(intervals, "compute_weightlifting_metrics", return_value={"training_load": 42}) as strength:
                strength_metadata = {**base_metadata, "type": "WeightTraining"}
                strength_metrics = intervals.parse_activity(strength_path, strength_metadata)
                strength.assert_called_once()
                self.assertEqual(strength_metrics["training_load"], 42)
    
    # Mock responses for testing
    def mock_activities_response(self, test_case):
        test_cases = dict()
        valid = [
            {
                "id": 12345,
                "startTimeLocal": "2023-01-01T10:00:00Z",
                "sportType": "cycling",
                "distance": 10000,
                "duration": 3600,
            },
            {
                "id": 67890,
                "startTimeLocal": "2023-01-02T10:00:00Z",
                "sportType": "running",
                "distance": 5000,
                "duration": 1800,
            },
        ]
        no_activities = []
        test_cases["valid"] = valid
        test_cases["no_activities"] = no_activities

        response = Mock()
        response.text = json.dumps(test_cases[test_case])
        return response

    def mock_athlete_fields(self, test_case):
        test_cases = dict()
        valid = {
            "id": "12345",
            "sportSettings": [
                {
                    "mmp_model": {
                        'type': 'FFT_CURVES',
                        'criticalPower': 166,
                        'wPrime': 10800,
                        'pMax': 898,
                        'inputPointIndexes': [109],
                        'ftp': 170,
                    }
                }
            ],
        }
        no_sport_settings = {
            "id": 0,
            "username": ""
        }
        no_mmp_model = {
            "id": 0,
            "username": "",
            "sportSettings": [
                {"mmp_model": None}
            ],
        }
        no_ftp_in_mmp_model = {
            "id": 0,
            "username": "",
            "sportSettings": [
                {
                    "mmp_model": {
                        'type': 'FFT_CURVES',
                        'ftp': None,
                    }
                }
            ],
        }
        test_cases["valid"] = valid
        test_cases["no_sport_settings"] = no_sport_settings
        test_cases["no_mmp_model"] = no_mmp_model
        test_cases["no_ftp_in_mmp_model"] = no_ftp_in_mmp_model
        return test_cases[test_case]

    def test_compute_bike_metrics_calculates_normal_stream_metrics(self):
        intervals = self.make_intervals("valid")
        df = pd.DataFrame({
            "time": [0, 30, 60],
            "watts": [100, 200, 300],
            "cadence": [80, 90, 100],
            "heartrate": [140, 150, 160],
            "velocity_smooth": [10.0, 11.0, 12.0],
        })

        metrics = intervals.compute_bike_metrics(df, ftp=200)

        self.assertAlmostEqual(metrics["avg_power"], 200.0)
        self.assertGreater(metrics["normalized_power"], 0)
        self.assertAlmostEqual(metrics["intensity_factor"], metrics["normalized_power"] / 200)
        self.assertGreater(metrics["tss"], 0)
        self.assertEqual(metrics["total_time"], 90.0)
        self.assertIn("zone_times", metrics)
        self.assertIn("segment_times", metrics)


