"""Synthetic schedules and stopwatch checks only."""

import csv
from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from tools.party_trial import COMMANDS, USAGE, main


class Terminal(StringIO):
    def isatty(self) -> bool:
        return True


class PartyTrial(unittest.TestCase):
    def run_cli(self, args: list[str], markers: str = "") -> tuple[int, str]:
        out = StringIO()
        with redirect_stdout(out):
            status = main(args, Terminal(markers))
        return status, out.getvalue()

    def test_command_boundary(self):
        self.assertEqual(set(COMMANDS), {"plan", "pilot"})
        with redirect_stdout(StringIO()) as out, self.assertRaises(SystemExit) as refused:
            main(["unknown", "1"], Terminal())
        self.assertEqual(refused.exception.code, USAGE)
        self.assertEqual(out.getvalue(), "")

    def test_matched_schedule(self):
        args = ["plan", "0", "4294967295", "18", "9"]
        status, output = self.run_cli(args)
        self.assertEqual(status, 0)
        self.assertEqual(output, self.run_cli(args)[1])
        rows = list(csv.DictReader(StringIO(output)))
        self.assertEqual(len(rows), 16)
        for index, seed in enumerate(args[1:]):
            block = rows[index * 4:index * 4 + 4]
            self.assertEqual({r["seed_id"] for r in block}, {seed})
            self.assertEqual({r["focal_seat"] for r in block}, set("0123"))
            self.assertEqual({r["characters_by_seat"] for r in block}, {"ABCD" if index < 2 else "BCDA"})
            self.assertEqual(sum(r["first"] == "stock" for r in block), 2)
        for seat in "0123":
            self.assertEqual(sum(r["first"] == "stock" for r in rows if r["focal_seat"] == seat), 2)
        for row in rows:
            self.assertEqual({row["first"], row["second"]}, {"candidate", "stock"})
            self.assertEqual((row["kind"], row["board"], row["all_cpu_levels"]),
                             ("plan", "Chilly Waters", "strongest stock"))

    def test_refuse_bad_arguments_before_output(self):
        batch = ["plan", *map(str, range(32))]
        self.assertEqual(len(self.run_cli(batch)[1].splitlines()), 129)
        pilot = ["pilot", "a" * 40, "4", "2"]
        invalid = [[], ["plan"], ["plan", "9", "9"], [*batch, "32"],
                   ["pilot"], [*pilot, "extra"], [*pilot[:3], "0"], [*pilot[:3], "33"]]
        for value in ["", "0.5", "01", "-1", "４", "<b>", "../in", "4294967296", "9" * 41]:
            invalid.append(["plan", "1", value])
            for index in (1, 2, 3):
                invalid.append([*pilot[:index], value, *pilot[index + 1:]])
        for args in invalid:
            with self.subTest(args=args), redirect_stdout(StringIO()) as out:
                with self.assertRaises(SystemExit):
                    main(args, Terminal())
                self.assertEqual(out.getvalue(), "")

    def test_wall_time_includes_failure(self):
        args = ["pilot", "b" * 40, "7", "3"]
        with patch("time.monotonic_ns", side_effect=[90, 900_000_000_090]):
            status, result = self.run_cli(args, "go\ndone\nfail\ndone\n")
        self.assertEqual(status, 0)
        self.assertIn(f"engine={args[1]} settings=7 planned=3", result)
        self.assertIn("complete=2 failed=1 unmarked=0 wall_ns=900000000000", result)
        self.assertIn("Manual completions per wall hour = 8\n", result)

    def test_incomplete_or_invalid_pilot_has_no_rate(self):
        args = ["pilot", "c" * 40, "1", "2"]
        with self.assertRaises(SystemExit):
            main(args, StringIO("go\ndone\ndone\n"))
        with self.assertRaises(SystemExit):
            self.run_cli(args, "bad\n")
        for marker in ["", "done", "done!\n", "3\n", "../x\n", "<b>\n", "done" * 100]:
            with self.subTest(marker=marker), patch("time.monotonic_ns", side_effect=[1, 9]):
                status, result = self.run_cli(args, "go\ndone\n" + marker)
                self.assertEqual(status, 1)
                self.assertIn("complete=1 failed=0 unmarked=1 wall_ns=8", result)
                self.assertNotIn("per wall hour", result)
        for end, markers in [(1, "done\ndone\n"), (0, "done\nfail\n"), (2, "fail\nfail\n")]:
            with patch("time.monotonic_ns", side_effect=[1, end]):
                status, result = self.run_cli(args, "go\n" + markers)
                self.assertEqual(status, 1)
                self.assertNotIn("per wall hour", result)
