"""Count native checks and discovered Python cases, including incomplete runs."""
# Last line: yes
# Done: Fail when any selected suite lacks a complete set of successful results.

import re
import subprocess
import unittest
from dataclasses import dataclass


@dataclass
class Counts:
    passed: int = 0
    failed: int = 0
    unrun: int = 0

    def show(self, name):
        print(f"{name}: {self.passed} passed, {self.failed} failed, {self.unrun} not run", flush=True)


def report(suites):
    total = Counts()
    for name, counts in suites.items():
        if counts is None:
            print(f"{name}: totals unavailable. Mend: Check the build and run make native.")
            continue
        counts.show(name)
        total.passed += counts.passed
        total.failed += counts.failed
        total.unrun += counts.unrun
    total.show("Overall (known counts only)" if None in suites.values() else "Overall")
    return bool(suites) and all(c and c.passed and not c.failed and not c.unrun for c in suites.values())


class Cases(unittest.TextTestResult):
    passed = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed += 1

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        fixture = "" if test.countTestCases() else "fixture "
        self.stream.writeln(f"\nnot run: {fixture}{test} ({reason})")


def python_cases(suite, stream=None):
    selected = suite.countTestCases()
    result = Cases(unittest.TextTestRunner(stream=stream).stream, True, 0)
    suite.run(result)
    result.printErrors()
    # Several failing subtests can belong to one discovered method. Class and
    # module setup errors have no test cases of their own.
    failures = {getattr(case, "test_case", case) for case, _ in
                result.failures + result.errors + result.expectedFailures if case.countTestCases()}
    failures.update(result.unexpectedSuccesses)
    passed = result.passed
    # unittest accepts skips, including teardown skips after all methods passed.
    ok = result.wasSuccessful() and not result.skipped
    return Counts(passed, len(failures), selected - passed - len(failures)), ok


def native(suites):
    test = subprocess.run(["make", "--silent", "--no-print-directory", "native"], stdout=subprocess.PIPE, text=True)
    match = re.fullmatch(r"tests/observer\.c: (\d+) passed, (\d+) failed, (\d+) not run\n", test.stdout)
    suites["tests/observer.c"] = Counts(*map(int, match.groups())) if match else None
    if not match:
        print(test.stdout)
    suites["Python"], ok = python_cases(unittest.defaultTestLoader.discover("tests"))
    return bool(match) and not test.returncode and ok


if __name__ == "__main__":
    results = {}
    success = native(results)
    raise SystemExit(not (report(results) and success))
