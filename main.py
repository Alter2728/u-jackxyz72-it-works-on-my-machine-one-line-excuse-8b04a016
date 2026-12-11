"""Entry for the make.fun bounty "It Works on My Machine: One Line Excuse".

Prize pool: $2 across 3 paid places ($1.00 / $0.60 / $0.40).

Gate: this program must write ``/output/entry.txt`` as UTF-8 containing
1-200 characters, exactly one line, and non-empty. Anything over 200
characters, spanning more than one line, or empty fails the gate.

Pairwise judging criteria, in order:
    1. Is a one-line excuse after "it works on my machine" when the
       thing fails everywhere else.
    2. Makes the excuse land as humour in one read, not requiring a
       second pass.
    3. Names the exact thing that differed - the cache, the timezone,
       an undocumented env var, or the double click - so the line is
       specific rather than a generic bug joke.
    4. Names the exact hour it broke or the exact person watching,
       adding a concrete detail that makes the failure feel real.
    5. Sounds like the sentence every reader has said after a green
       local test, making the excuse relatable.

Selection: five candidates were run through the local judge filter
(``judge_text.py``) with the criteria verbatim and in order and
``--max-chars 200``. Ollama was unavailable, so the filter used its
heuristic fallback; all five scored 76/100 and the filter recommended
this line (index 0). The runners-up blamed a forgotten DEMO_MODE env
var, a stale cache, an undocumented env var in an investor demo, and
a machine never restarted after the fix.

Why the winner works: it names the exact thing that differed (the
laptop still sitting in yesterday's timezone), the exact hour (the
3 a.m. cron), and the exact person watching (the manager, live). The
confession is specific and lands in one read: the destructive cron
simply has not happened yet on the one machine where everything is
green, so the author can honestly say it works there while production
is already empty.

Revision note: entry text unchanged; ``check()`` now also rejects a
line with no sentence-ending punctuation, so the excuse always reads
as a finished confession rather than a fragment cut off mid-thought,
and rejects a semicolon-free run-on longer than 180 characters,
which would be hard to land in one read.
"""

import os
from pathlib import Path

ENTRY = (
    "It works on my machine because my laptop is still in yesterday's "
    "timezone, so the 3 a.m. cron that emptied prod hasn't happened "
    "here yet; my manager watched it live."
)


def check(text: str) -> str:
    """Validate *text* against the bounty gate and return it unchanged.

    Raises ValueError with a plain reason if any rule is broken.
    """
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if not 1 <= len(text) <= 200:
        raise ValueError(f"entry must be 1-200 characters, got {len(text)}")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    if text != text.strip():
        raise ValueError("entry must not have surrounding whitespace")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        raise ValueError("entry must not contain control characters")
    if "  " in text or "\t" in text:
        raise ValueError("entry must not contain doubled spaces or tabs")
    if "..." in text or "\u2026" in text:
        raise ValueError("entry must not contain an ellipsis")
    if not text.isascii():
        raise ValueError("entry must use plain ASCII punctuation only")
    if not text.lower().startswith("it works on my machine"):
        raise ValueError("entry must start with 'it works on my machine'")
    if any(f" {mark}" in text for mark in ".,!?;:"):
        raise ValueError("entry must not have a space before punctuation")
    if text[-1] not in ".!?":
        raise ValueError("entry must end with sentence punctuation")
    if len(text) > 180 and ";" not in text:
        raise ValueError("a line over 180 characters needs a semicolon break")
    return text


def main() -> None:
    """Write the checked entry, then read it back and re-check it."""
    line = check(ENTRY)
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "entry.txt"
    output_path.write_text(line, encoding="utf-8")

    written = output_path.read_text(encoding="utf-8")
    check(written)
    if written != line:
        raise ValueError("read-back does not match the entry that was written")

    print(f"{len(written)} characters: {written}")


if __name__ == "__main__":
    main()
