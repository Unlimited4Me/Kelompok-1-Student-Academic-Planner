"""Unit checks for the expo academic revision; no graphical display required.
Run with the project's installed dependencies: python tests/test_academic.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from main import date_input_ok, time_input_ok
from pages.course_page import positive_credits, count_remaining_tasks


class AcademicChecks(unittest.TestCase):
    def test_credits_valid(self):
        for value, expected in [("1", 1), ("03", 3), ("99", 99)]:
            with self.subTest(value=value):
                self.assertEqual(positive_credits(value), expected)

    def test_credits_invalid(self):
        for value in ("", "0", "-1", "3.5", "abc", "²", None):
            with self.subTest(value=value):
                self.assertIsNone(positive_credits(value))

    def test_dates_valid(self):
        for value in ("2026-12-03", "2028-02-29", "0001-01-01"):
            self.assertTrue(date_input_ok(value), value)

    def test_dates_invalid(self):
        for value in ("20261203", "2026-W49-4", "2026-2-03", "2026-02-29", "", None):
            self.assertFalse(date_input_ok(value), value)

    def test_times_valid(self):
        for value in ("00:00", "09:05", "23:59"):
            self.assertTrue(time_input_ok(value), value)
        self.assertTrue(time_input_ok("", optional=True))

    def test_times_invalid(self):
        for value in ("9:5", "09:5", "9:05", "24:00", "12:60", "09:05:00", "", None, "09:٠٥"):
            self.assertFalse(time_input_ok(value), value)

    def test_recursive_empty_and_single(self):
        self.assertEqual(count_remaining_tasks([]), 0)
        self.assertEqual(count_remaining_tasks([{"status": "Not Started"}]), 1)
        self.assertEqual(count_remaining_tasks([{"status": "Completed"}]), 0)

    def test_recursive_mixed_and_large(self):
        for size in (3, 4, 10001):
            tasks = [{"status": "Not Started" if i % 3 else "Completed"} for i in range(size)]
            self.assertEqual(count_remaining_tasks(tasks), sum(t["status"] == "Not Started" for t in tasks))


if __name__ == "__main__":
    unittest.main(verbosity=2)
