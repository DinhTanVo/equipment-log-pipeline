import unittest
from unittest.mock import patch

import config
from main import run
from sql_query import SQL_QUERIES
from transform import validate

START = config.START_UTC
END = config.END_UTC


class PipelineTests(unittest.TestCase):
    def test_flip_chip_both_sources(self):
        results = []
        for source in ("sqlite", "mes_fixture"):
            clean, rejected = run(source, "flip_chip_x_offset", "E09A", START, END)
            self.assertEqual([(r["source_record_id"], r["value"]) for r in clean],
                             [("F001", 0.18), ("F004", 0.18)])
            results.append(sorted(r["reason"] for r in rejected))
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[0], ["Exact duplicate", "Invalid numeric measurement", "Missing measurement"])

    def test_reflow_both_sources(self):
        for source in ("sqlite", "mes_fixture"):
            clean, rejected = run(source, "reflow_peak_temp", "OVEN-01", START, END)
            self.assertEqual([r["value"] for r in clean], [243.6, 245.1])
            self.assertEqual([r["reason"] for r in rejected], ["Missing measurement"])

    def test_empty_and_end_exclusive(self):
        for source in ("sqlite", "mes_fixture"):
            self.assertEqual(run(source, "flip_chip_x_offset", "UNKNOWN", START, END), ([], []))
            self.assertEqual(run(source, "flip_chip_x_offset", "E09A", START,
                                 "2026-01-06T08:01:00Z"), ([], []))

    def test_conflicting_id(self):
        row = dict(source_record_id="X", equipment_id="E09A", timestamp_utc=START,
                   raw_value=0.1, unit="um")
        clean, rejected = validate([row, {**row, "raw_value": 0.2}], "sqlite",
                                   config.QUERY_PROFILES["flip_chip_x_offset"])
        self.assertEqual(clean, [])
        self.assertEqual(len(rejected), 2)
        self.assertTrue(all("Conflicting" in r["reason"] for r in rejected))

    def test_new_query_without_runner_changes(self):
        query = SQL_QUERIES["flip_chip_x_offset"].replace(
            "ORDER BY recorded_at, record_id",
            "AND record_id = 'F004' ORDER BY recorded_at, record_id",
        )
        with patch.dict(SQL_QUERIES, {"new_offset": query}), patch.dict(
            config.QUERY_PROFILES,
            {"new_offset": config.QUERY_PROFILES["flip_chip_x_offset"]},
        ):
            clean, rejected = run("sqlite", "new_offset", "E09A", START, END)
        self.assertEqual([row["source_record_id"] for row in clean], ["F004"])
        self.assertEqual(rejected, [])

    def test_missing_sql_query(self):
        with patch.dict(config.QUERY_PROFILES, {
            "missing_sql": config.QUERY_PROFILES["flip_chip_x_offset"],
        }):
            with self.assertRaisesRegex(ValueError, "No SQL query registered"):
                run("sqlite", "missing_sql", "E09A", START, END)

    def test_invalid_window(self):
        with self.assertRaises(ValueError):
            run("sqlite", "flip_chip_x_offset", "E09A", END, START)
