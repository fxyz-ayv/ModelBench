import unittest
from modelbench import summarize


class SummaryTests(unittest.TestCase):
    def test_median(self):
        self.assertEqual(summarize([{"seconds": 1}, {"seconds": 3}, {"error": "failed"}]),
                         {"successful_runs": 2, "median_seconds": 2})

    def test_empty(self):
        self.assertIsNone(summarize([])["median_seconds"])


if __name__ == "__main__":
    unittest.main()
