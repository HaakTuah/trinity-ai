"""#18: failures and incomplete checks must never count as passes."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tools import live
from tools.live import results


class TestResults(unittest.TestCase):
    def test_discovered_outcomes(self):
        class Examples(unittest.TestCase):
            def test_ok(self):
                pass

            def test_bad(self):
                for i in range(2):
                    with self.subTest(i=i):
                        self.fail("broken")

            def test_unavailable(self):
                self.skipTest("absent")

        output = StringIO()
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(Examples)
        counts, ok = results.python_cases(suite, output)
        self.assertFalse(ok)
        self.assertEqual(counts, results.Counts(1, 1, 1))
        self.assertIn("absent", output.getvalue())
        with redirect_stdout(output):
            self.assertFalse(results.report({"C": results.Counts(3), "Python": counts}))
            self.assertFalse(results.report({"Python": results.Counts(1, 0, 1)}))
        self.assertIn("Overall: 4 passed, 1 failed, 1 not run", output.getvalue())

    def test_skipped_teardown_keeps_method_count_but_fails_suite(self):
        class Example(unittest.TestCase):
            def test_ok(self):
                pass

            @classmethod
            def tearDownClass(cls):
                raise unittest.SkipTest("cleanup unavailable")

        output = StringIO()
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(Example)
        counts, ok = results.python_cases(suite, output)
        self.assertEqual(counts, results.Counts(1, 0, 0))
        self.assertFalse(ok)
        self.assertIn("fixture tearDownClass", output.getvalue())
        self.assertIn("cleanup unavailable", output.getvalue())

    def test_interrupted_and_invalid_trials(self):
        counts = results.Counts(unrun=4)
        live.progress(counts, b">+>")
        self.assertEqual(counts, results.Counts(1, 1, 2))
        for malformed in (b"+", b">>>", b">+>+", b"?"):
            with self.subTest(malformed=malformed), self.assertRaises(SystemExit):
                live.progress(results.Counts(unrun=1), malformed)

    def test_missing_input_stays_offline(self):
        output = StringIO()
        with TemporaryDirectory(dir="build") as tmp, patch.object(live, "CACHE", Path(tmp)), \
                patch.object(live, "fetch", side_effect=AssertionError("unexpected download")), \
                patch("sys.argv", ["tools.live"]), redirect_stdout(output):
            with self.assertRaisesRegex(SystemExit, "Invalid build input") as rejected:
                live.main()
        self.assertRegex(str(rejected.exception),
                         r"Remove only the bad cache entry.*make setup.*python3 -B -m tools\.live --prepare.*retry")
        self.assertIn(f"Overall: 0 passed, 0 failed, {live.selected()} not run", output.getvalue())
