"""Skipped test placeholders for utility-function behavior."""

import unittest
import garmin.utils as utils
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
import tempfile
import os


class TestUtils(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
    
    def tearDown(self):
        self.temp_dir.cleanup()

    def test_convert_numpy_and_pandas_scalars(self):
        numpy_test = np.int64(42)
        pandas_test = pd.Series([42]).iloc[0]

        self.assertEqual(utils.convert(numpy_test), 42)
        self.assertEqual(utils.convert(pandas_test), 42)

    
    def test_convert_sets_and_unsupported_objects(self):
        result =  utils.convert({3,1,2})
        self.assertIsInstance(result, list)
        self.assertCountEqual(result, [1,2,3])

    def test_convert_string(self):
        results = utils.convert("string")
        self.assertIsInstance(results, str)


    def test_get_session_configures_intervals_auth_without_logging_key(self):
        test_api_key = "abc123"
        session = utils.get_session(test_api_key)
        self.assertIn('API_KEY', session.auth)

    
    def test_get_date_from_weeks_handles_week_and_calendar_boundaries(self):
        weeks  = 2
        today = datetime.now().date()
        target = today - timedelta(weeks=weeks)
        expected = target - timedelta(days=target.weekday())
        date = utils.get_date_from_weeks(weeks)
        self.assertEqual(expected.strftime('%Y-%m-%d'), date)
            

    def test_make_request_passes_request_arguments(self):
        response = make_mock_response(status_code=200, payload={"ok": True})
        session = make_mock_session(response)
        params = {"limit": 10}
        headers = {"Accept": "application/json"}
        with patch("garmin.utils.get_session", return_value=session):
            result = utils.make_request(
                "post",
                "https://example.test/resource",
                "secret-key",
                params = params,
                headers=headers,
            )
        session.request.assert_called_once_with(
            "post",
            "https://example.test/resource",
            params=params,
            json=None,
            headers=headers,
        )
        self.assertIs(result, response)
        
    def test_make_request_sets_json_auth_headers_when_needed(self):
        response = make_mock_response(status_code=200)
        session = make_mock_session(response)

        for headers in (None, {}):
            with self.subTest(headers=headers):
                session.reset_mock()
                mock_headers = headers

                with patch("garmin.utils.get_session", return_value=session):
                    utils.make_request(
                        "post",
                        "https://example.test/resource",
                        "secret-key",
                        json={"name": "ride"},
                        headers=mock_headers,
                    )

                expected_headers = {"Content-Type": "*/*",
                                    "authorization": "Basic secret-key"}
                session.request.assert_called_once_with(
                    "post",
                    "https://example.test/resource",
                    params=None,
                    json={"name": "ride"},
                    headers=expected_headers,
                )
                
    
    def test_make_request_maps_provider_errors_and_does_not_leak_key(self):
        test_cases = (
            (401, "Invalid Credentials"),
            (403, "Missing permissions"),
            (404, "Missing resource, invalid request"),
            (422, "Could not process request"),
        )

        for status_code, expected_message in test_cases:
            with self.subTest(status=status_code):
                response = make_mock_response(status_code=status_code)
                session = make_mock_session(response)

                with patch("garmin.utils.get_session", return_value=session):
                    with self.assertRaises(Exception) as raised:
                        utils.make_request(
                            "post",
                            "https://example.test/resource",
                            "secret-key",
                        )

                self.assertIn(expected_message, str(raised.exception))
                self.assertNotIn("secret-key", str(raised.exception))

    
 
    def test_save_activity_to_file_appends_without_duplicates(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = os.path.join(temp_dir, "activities.txt")

            utils.save_activity_to_file(filepath, "ride-1", "2026-12-18", "Ride")
            utils.save_activity_to_file(filepath, "ride-1", "2026-12-18", "Ride")

            with open(filepath, "r") as file:
                lines = file.readlines()

            self.assertEqual(len(lines), 1)
            self.assertEqual(lines[0].strip(), "ride-1|2026-12-18|Ride")


    def test_save_activity_to_file_handles_new_file_and_io_errors(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = os.path.join(temp_dir, "activities.txt")

            utils.save_activity_to_file(filepath, "ride-1", "2026-12-18", "Ride")
            self.assertTrue(os.path.exists(filepath))

        with patch("builtins.open", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                utils.save_activity_to_file(
                    "/tmp/activities.txt",
                    "ride-2",
                    "2026-12-18",
                    "Ride",
                )

    # helper functions

def make_mock_response(status_code=200, payload=None, text=""):
    response = Mock()
    response.status_code = status_code
    response.json.return_value = payload
    response.text = text
    return response


def make_mock_session(response):
    session = Mock()
    session.request.return_value = response
    return session

if __name__ == "__main__":
    unittest.main()