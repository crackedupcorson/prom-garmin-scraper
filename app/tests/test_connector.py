import os
import unittest
import tempfile
from unittest.mock import PropertyMock, patch
from garmin.connector import Connector
from garth.exc import GarthException

class TestConnector(unittest.TestCase):

    def setUp(self):
        # Create a temporary directory for GARTH_FOLDER
        self.temp_dir = tempfile.TemporaryDirectory()
        self.garth_folder = self.temp_dir.name

    def tearDown(self):
        self.temp_dir.cleanup()

    @patch("garmin.connector.garth")
    def test_init_already_logged_in(self, mock_garth):
        with patch.dict(os.environ, {"GARMIN_USER": "test_user", "GARTH_FOLDER": self.garth_folder, "GARMIN_PASS": "test_pass"}):
            # Mock the garth functions
            mock_garth.resume.return_value = None
            mock_garth.client.username = "test_user"

            # Create an instance of Connector
            connector = Connector()

            # Check that login and save were not called
            mock_garth.login.assert_not_called()
            mock_garth.save.assert_not_called()

    @patch("garmin.connector.garth")
    @patch("garmin.connector.logger")
    def test_init_not_logged_in_does_not_log_credentials(self, mock_logger, mock_garth):
        with patch.dict(os.environ, {"GARMIN_USER": "test_user", "GARTH_FOLDER": self.garth_folder, "GARMIN_PASS": "test_pass"}):
            # Mock the garth functions
            mock_garth.resume.side_effect = FileNotFoundError
            mock_garth.client.username = None

            # Create an instance of Connector
            connector = Connector()

            # Check that login and save were called
            mock_garth.login.assert_called_once_with("test_user", "test_pass")
            mock_garth.save.assert_called_once_with(self.garth_folder)

            logged_values = " ".join(
                str(argument)
                for call in mock_logger.method_calls
                for argument in call.args
            )
            self.assertNotIn("test_user", logged_values)
            self.assertNotIn("test_pass", logged_values)
            self.assertFalse(connector.is_logged_in())


    @patch("garmin.connector.os.makedirs")
    @patch("garmin.connector.os.path.isdir", return_value=False)
    @patch("garmin.connector.garth")
    def test_init_no_garth_folder(self, mock_garth, mock_isdir, mock_makedirs):
        with patch.dict(os.environ, {"GARMIN_USER": "test_user", "GARTH_FOLDER": "/tmp/new-folder", "GARMIN_PASS": "test_pass"}):
            Connector()
            mock_makedirs.assert_called_once_with("/tmp/new-folder", exist_ok=True)

        
    @patch("garmin.connector.garth")
    @patch("garmin.connector.logger")
    def test_init_garth_exception(self, mock_logger, mock_garth):
        with patch.dict(os.environ, {"GARTH_FOLDER": self.garth_folder}):
            # Accessing the username property should raise the OAuth exception.
            type(mock_garth.client).username = PropertyMock(side_effect=GarthException("invalid"))
            mock_garth.login.return_value = False

            Connector()

    
            logged_values = " ".join(
                str(argument)
                for call in mock_logger.method_calls
                for argument in call.args
            )
            self.assertIn("Garmin OAuth session is expired; login required", logged_values)
            self.assertIs(mock_garth.login.return_value, False)



if __name__ == "__main__":
    unittest.main()
