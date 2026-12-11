"""Pre-commit guard: refuse commits that look like they contain real banking data.

Blocks:
- any staged file under data/private/ or runs/
- IBAN-shaped strings (e.g. CH93 0076 2011 6238 5295 7)
- 13-19 digit card-number-shaped strings

Synthetic fixtures must use obviously fake values that don't match these
patterns (e.g. "ACCT-0001"). If this blocks a false positive, change the
fixture, not the check.
"""

import re
import sys
from pathlib import Path

BLOCKED_DIRS = ("data/private/", "runs/", "notes/")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){2,7}(?:\s?[A-Z0-9]{1,4})?\b")
CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".lock"}


def check(path: Path) -> list[str]:
    problems = []
    posix = path.as_posix()
    if posix.startswith(BLOCKED_DIRS):
        return [f"{posix}: private folder, must not be committed"]
    if path.suffix in SKIP_SUFFIXES or path.name == "check_no_private_data.py":
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, FileNotFoundError):
        return []
    for lineno, line in enumerate(text.splitlines(), 1):
        if IBAN.search(line):
            problems.append(f"{posix}:{lineno}: looks like an IBAN")
        if CARD.search(line):
            problems.append(f"{posix}:{lineno}: looks like a card number")
    return problems


def main(argv: list[str]) -> int:
    problems = [p for arg in argv for p in check(Path(arg))]
    for p in problems:
        print(p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
