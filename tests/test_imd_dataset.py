"""Tests for the IMD weather CSV adapter."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.download_imd_pune_dataset import normalize_imd_rows, parse_date, parse_number


class ImdDatasetTests(unittest.TestCase):
    def test_normalizes_source_headers_and_computes_daily_midpoint(self):
        source = [
            {"Date": "2024-01-01", "Rain": "0.0", "Temp Max": "30.0", "Temp Min": "16.0"},
            {"Date": "2024-01-02", "Rain": "1.2", "Temp Max": "28", "Temp Min": "18"},
        ]
        records = normalize_imd_rows(source, setpoint_c=24)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["timestamp"], "2024-01-01")
        self.assertEqual(records[0]["measured_temperature_c"], 23.0)
        self.assertEqual(records[0]["temp_max_c"], 30.0)
        self.assertEqual(records[0]["temp_min_c"], 16.0)
        self.assertEqual(records[0]["rain_mm"], 0.0)

    def test_skips_rows_with_missing_temperature(self):
        source = [
            {"Date": "2024-01-01", "Rain": "", "Temp Max": "", "Temp Min": "16"},
            {"Date": "2024-01-02", "Rain": "0", "Temp Max": "28", "Temp Min": "18"},
        ]
        records = normalize_imd_rows(source, setpoint_c=25)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["sample_id"], 1)

    def test_rejects_minimum_above_maximum(self):
        source = [
            {"Date": "2024-01-01", "Rain": "0", "Temp Max": "15", "Temp Min": "20"}
        ]
        with self.assertRaises(ValueError):
            normalize_imd_rows(source, setpoint_c=24)

    def test_date_and_missing_number_parsing(self):
        self.assertEqual(parse_date("01-02-2024"), "2024-02-01")
        self.assertIsNone(parse_number("NA"))
        self.assertIsNone(parse_number("-9999"))


if __name__ == "__main__":
    unittest.main()
