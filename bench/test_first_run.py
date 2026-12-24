import unittest

import nba_preview
from probe_transparency import history_flags


class FirstRun(unittest.TestCase):
    def test_uptime_disclaimer_is_not_history(self):
        page = "This does not measure uptime or every quote. <a>Incident list (JSON)</a>"
        self.assertEqual(history_flags(page), (False, True))
        for text in ("does not\n  measure uptime", "does not <b>measure</b> uptime",
                     "doesn\u2019t currently track uptime", "doesn&#39;t show uptime"):
            self.assertFalse(history_flags(text)[0], text)
        self.assertEqual(history_flags("99.9% Uptime over 90 days"), (True, False))

    def test_preview_says_why_nothing_was_counted(self):
        def note(status, sample):
            return nba_preview.explain({"status": status, "sample": sample})

        self.assertIn("60 requests per hour", note(429, None))
        self.assertIn("No reply", note(None, None))
        self.assertIn("HTTP 503", note(503, None))
        self.assertIn("off season", note(200, {"events": 0}))
        self.assertIsNone(note(200, {"events": 3}))


if __name__ == "__main__":
    unittest.main()
