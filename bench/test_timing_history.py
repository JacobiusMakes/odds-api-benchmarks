import json
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

import generate_results
import probe_latency


class TimingHistoryTests(unittest.TestCase):
    def test_legacy_status_sets_and_missing_percentile(self):
        cases = [
            ([200], 20, 20, {200: 20}),
            ([401], 20, 0, {401: 20}),
            ([401, 429], 20, 0, None),
            ([200, 429], 20, None, None),
            ([200, 204], 20, 20, None),
            ([], 0, 0, {}),
        ]
        for statuses, replies, expected_2xx, counts in cases:
            with self.subTest(statuses=statuses):
                entry = {"response_statuses_seen": statuses, "n_ok": replies, "errors": 20 - replies}
                self.assertEqual(generate_results.http_outcomes(entry), (20, expected_2xx, counts))
        self.assertIsNone(generate_results.p95_of({"median_s": .5, "p90_s": 1}))

    def test_mixed_new_run_and_excluded_warmup(self):
        target = {"label": "fixture", "url": "https://example.invalid/fixture"}
        responses = [
            {"status": code, "elapsed_s": .1, "error": None}
            for code in (301, 200, 429, 200)
        ] + [{"status": None, "elapsed_s": .2, "error": "timeout"}]
        with tempfile.TemporaryDirectory() as temp:
            with ExitStack() as stack:
                stack.enter_context(patch.object(probe_latency, "N", 4))
                vendors = {"test": {"name": "Test", "latency_target": target}}
                stack.enter_context(patch.object(probe_latency, "load_vendors", return_value=vendors))
                fetch = stack.enter_context(patch.object(probe_latency, "fetch", side_effect=responses))
                stack.enter_context(patch.object(probe_latency.time, "sleep"))
                probe_latency.main(temp)
            self.assertEqual(fetch.call_count, 5)
            entry = json.loads((Path(temp) / "latency.json").read_text())["vendors"]["test"]
        self.assertEqual(entry["response_statuses_seen"], [200, 429])
        self.assertEqual(entry["response_status_counts"], {"200": 2, "429": 1})
        self.assertEqual((entry["n_ok"], entry["errors"]), (3, 1))
        self.assertEqual(generate_results.http_outcomes(entry), (4, 2, {200: 2, 429: 1}))

    def test_contradictory_status_counts_stop_generation(self):
        entry = {"n_attempted": 3, "n_ok": 3, "errors": 0, "response_statuses_seen": [200, 401]}
        for counts in ({"200": 3}, {"200": 1, "401": 1}, {"200": 3, "401": 0}):
            with self.subTest(counts=counts), self.assertRaises(ValueError):
                generate_results.http_outcomes(dict(entry, response_status_counts=counts))
