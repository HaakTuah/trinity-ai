# Paired v9 with the #26 type supplement, 2026-12-27 UTC

Codex offline runtime check on a separate copy of the paired v9 trial
in RESULT.md. The original v9 trial stayed unchanged. The supplement
provides a real exception traceback for the slot error and scopes the
test override with patch.object. No paired static-check result is claimed.

GNU patch --dry-run and application both succeeded at strip level 1,
zero fuzz and no offsets. The two tools/results.py hunks applied at 5
and 107. The tests/test_results.py hunk applied at 108. No other source
changed.

- make test passed 388 C and 27 Python checks, exit 0.
- The real --with-native child ran 36 direct and 36 automatic trials
  across two loads. Overall 487 passed, none failed or unrun, exit 0.
  The CLI emitted 32 synthetic records. The package digest matched v9.
- Four isolated generator cases each reported Python 27/1/0 and make
  exit 2, including the adapter with DeprecationWarning suppressed.
  The v7 comparison again falsely passed only that case. No generator
  body ran.

Use the same offline controls and build/trial and build/paired trees as
RESULT.md. Run python3 -IBS build/variant.py with the verified supplement
path as its sole argument and build/types absent. It creates separate
copies under build/types/build, reusing the verified cache and locally
built RecompModTool. It omits prior package and object outputs. From
build/types run the copies of build/methods.py and build/clean.py as in
RESULT.md with an absolute LLVM directory for clean.py. The child was
compiled afresh. Slot rejection and valid-prefix ambiguity still apply.
SIGINT and binary forwarding were checked separately on paired v9 only.
