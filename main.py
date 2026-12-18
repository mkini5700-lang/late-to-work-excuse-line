#!/usr/bin/env python3
"""Write the funniest excuse for being late to work to $OUTPUT_DIR/entry.txt.

Stage 2 (final): the tournament winner after its tightening pass --
"spent twenty minutes in the parking lot rehearsing this excuse"
became "spent 20 minutes rehearsing excuses in my car. This was the
winner." so the self-pointing tag is replaced by a second, shorter
punchline that implies a car full of worse rejected excuses, the
lateness is priced exactly up front, and the em dash after "Sorry"
gives the confession its guilty pause. See TOURNAMENT.md for the
bracket and the revision table.

The entry is fixed text: no generator, no randomness, no network.
It is validated against the 1-140 character gate, then written
atomically (temp file in the same directory, flushed and fsynced,
chmod 0644 before the replace) so a reader never sees a partial
entry and the file lands with readable permissions.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "Sorry \u2014 I arrived on time, then spent 20 minutes "
    "rehearsing excuses in my car. This was the winner."
)
MAX_CHARS = 140


def validate(entry: str) -> None:
    if not 1 <= len(entry) <= MAX_CHARS:
        raise ValueError(f"entry must be 1-{MAX_CHARS} characters, got {len(entry)}")
    if not entry.strip():
        raise ValueError("entry must not be only white space")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    entry.encode("utf-8")  # the gate requires UTF-8 text


def write_atomically(target: Path, text: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=target.parent, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    validate(ENTRY)
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    write_atomically(output_dir / "entry.txt", ENTRY)


if __name__ == "__main__":
    main()
