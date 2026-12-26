"""Print a matched plan or time a manual stock pilot. No game access."""

import re
import sys
import time
from typing import TextIO

LIMIT = 32


def valid_id(value: str) -> bool:
    return bool(re.fullmatch(r"0|[1-9][0-9]{0,9}", value)) and int(value) < 2**32


def plan(seeds: list[str]) -> None:
    print("kind,board,seed_id,characters_by_seat,focal_seat,first,second,all_cpu_levels")
    for index, seed in enumerate(seeds):
        # Same lineup in both arms. Rotate characters after a pair of seed blocks.
        shift = (index // 2) % 4
        lineup = "ABCD"[shift:] + "ABCD"[:shift]
        for position in range(4):
            seat = (position + shift) % 4
            order = "stock,candidate" if (index + seat) % 2 == 0 else "candidate,stock"
            print(f"plan,Chilly Waters,{seed},{lineup},{seat},{order},strongest stock")


def pilot(keys: TextIO, commit: str, settings: str, attempts: int) -> int:
    if not keys.isatty():
        raise SystemExit("Use a local terminal for the manual pilot.")
    print(f"Manual stock pilot (unverified) engine={commit} settings={settings} planned={attempts}")
    print("Type go before setup. Mark each attempt done or fail. Press Enter after each.", flush=True)
    if keys.readline(4) != "go\n":
        raise SystemExit("Pilot cancelled before timing.")

    complete = failed = 0
    start = time.monotonic_ns()
    try:
        for attempt in range(1, attempts + 1):
            print(f"Attempt {attempt}/{attempts}", flush=True)
            marker = keys.readline(6)
            if marker == "done\n":
                complete += 1
            elif marker == "fail\n":
                failed += 1
            else:
                break
    except (KeyboardInterrupt, OSError, UnicodeError):
        pass
    elapsed = time.monotonic_ns() - start
    print(f"complete={complete} failed={failed} unmarked={attempts - complete - failed} wall_ns={elapsed}")
    if complete + failed != attempts or elapsed <= 0 or not complete:
        print("No rate. Check the clock, markers and failures before another pilot.")
        return 1
    print(f"Manual completions per wall hour = {complete * 3_600_000_000_000 / elapsed:.6g}")
    return 0


def _run_plan(seeds: list[str], _keys: TextIO) -> int:
    if not 1 <= len(seeds) <= LIMIT or not all(map(valid_id, seeds)) or len(set(seeds)) != len(seeds):
        raise SystemExit(USAGE)
    plan(seeds)
    return 0


def _run_pilot(args: list[str], keys: TextIO) -> int:
    if len(args) == 3:
        commit, settings, count = args
        if (re.fullmatch(r"[0-9a-f]{40}", commit) and valid_id(settings)
                and valid_id(count) and 1 <= int(count) <= LIMIT):
            return pilot(keys, commit, settings, int(count))
    raise SystemExit(USAGE)


COMMANDS = {
    "plan": ("SEED_ID [SEED_ID ...]", _run_plan),
    "pilot": ("ENGINE_COMMIT SETTINGS_ID ATTEMPTS", _run_pilot),
}
USAGE = "\n".join([
    "Use one of:",
    *(f"  python3 tools/party_trial.py {name} {usage}" for name, (usage, _) in COMMANDS.items()),
    "See docs/party-trial.md for the local setup sheet and admission checks.",
])


def main(args: list[str], keys: TextIO) -> int:
    if not args or args[0] not in COMMANDS:
        raise SystemExit(USAGE)
    _, run = COMMANDS[args[0]]
    return run(args[1:], keys)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:], sys.stdin))
    except (KeyboardInterrupt, OSError, UnicodeError):
        sys.exit("Pilot or output interrupted. Discard incomplete timing.")
