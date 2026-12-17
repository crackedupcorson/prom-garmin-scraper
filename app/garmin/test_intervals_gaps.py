"""Skipped test placeholders for Intervals parsing and calculation gaps."""

import unittest


class TestIntervalsGaps(unittest.TestCase):
    @unittest.skip("TODO: implement")
    def test_get_latest_activity_parses_header_and_first_row(self):
        pass

    @unittest.skip("TODO: implement")
    def test_get_latest_activity_handles_empty_or_malformed_csv(self):
        pass

    @unittest.skip("TODO: implement")
    def test_found_new_activity_creates_csv_on_first_fetch(self):
        pass

    @unittest.skip("TODO: implement")
    def test_found_new_activity_detects_changed_row_count(self):
        pass

    @unittest.skip("TODO: implement")
    def test_found_new_activity_handles_utf8_and_utf8_sig(self):
        pass

    @unittest.skip("TODO: implement")
    def test_found_new_activity_avoids_partial_write_on_failure(self):
        pass

    @unittest.skip("TODO: implement")
    def test_get_activity_streams_fetches_and_persists_expected_data(self):
        pass

    @unittest.skip("TODO: implement")
    def test_get_activity_streams_handles_missing_or_empty_streams(self):
        pass

    @unittest.skip("TODO: implement")
    def test_parse_activity_dispatches_by_activity_type(self):
        pass

    @unittest.skip("TODO: implement")
    def test_parse_activity_handles_missing_streams_and_malformed_csv(self):
        pass

    @unittest.skip("TODO: implement")
    def test_parse_activity_preserves_missing_values(self):
        pass

    @unittest.skip("TODO: implement")
    def test_parse_activity_normalizes_metadata_units_and_ftp(self):
        pass

    @unittest.skip("TODO: implement")
    def test_compute_bike_metrics_calculates_normal_stream_metrics(self):
        pass

    @unittest.skip("TODO: implement")
    def test_compute_bike_metrics_handles_missing_zero_and_empty_data(self):
        pass

    @unittest.skip("TODO: implement")
    def test_compute_bike_metrics_uses_indoor_outdoor_and_ftp_context(self):
        pass

    @unittest.skip("TODO: implement")
    def test_compute_rough_guess_bike_metrics_handles_fallback_columns(self):
        pass

    @unittest.skip("TODO: implement")
    def test_compute_rough_guess_bike_metrics_avoids_zero_power_cardiac_cost(self):
        pass

    @unittest.skip("TODO: implement")
    def test_compute_running_metrics_parses_running_data_and_missing_fields(self):
        pass

    @unittest.skip("TODO: implement")
    def test_compute_running_metrics_keeps_running_distinct(self):
        pass

    @unittest.skip("TODO: implement")
    def test_compute_weightlifting_metrics_parses_strength_data_and_missing_fields(self):
        pass

    @unittest.skip("TODO: implement")
    def test_compute_weightlifting_metrics_keeps_strength_distinct(self):
        pass
