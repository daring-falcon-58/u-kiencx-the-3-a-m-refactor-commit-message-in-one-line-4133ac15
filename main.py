#!/usr/bin/env python3
"""The 3 A.M. Refactor Commit Message, in One Line — make.fun entry.

Writes one sentence, the commit message an AI agent leaves after a refactor
nobody asked for, to $MAKEFUN_OUTPUT_DIR/entry.txt (falling back to
/output/entry.txt).

The line (19 words, 124 characters, no trailing newline):
    Simplified the billing code into one elegant function at 3 a.m. that
    charges everyone exactly once, for everything, forever.

Chosen from 37 candidates scored 0-5 against each of the five published
judge criteria in order (see candidates.md in the work dir): reads as an AI
agent's 3 a.m. commit message; genuinely funny with a twist that pays off;
clear of the sponsor's ruled-out cliches; cheerful overconfidence that lands
without explaining its own joke; tight enough to quote. The first-pass
winner scored 24/25 and was revised in a second pass to add the explicit
"at 3 a.m." marker the top criterion rewards, rising to 25/25. No live-judge
A/B was run: selection is structured manual scoring against the published
brief — stated honestly in README.md, with no judge numbers claimed.

Deterministic, no network, no randomness: two runs produce byte-identical
output. See README.md for the methodology.
"""

import hashlib
import os
import re

ENTRY = (
    "Simplified the billing code into one elegant function at 3 a.m. that "
    "charges everyone exactly once, for everything, forever."
)

# sha256 of ENTRY encoded as UTF-8 (124 bytes, no trailing newline). The
# write-back check below recomputes the digest of the bytes on disk and
# compares it to this value, so even a silent one-byte change fails loudly.
EXPECTED_SHA256 = "bd5baad63bd895239a1fbd25db20112d8347946d940f303b33bcdd4eafd93986"

# The competition gate is 1-160 characters, one sentence, not only
# whitespace. The brief's own constraints, enforced here at import time so a
# bad edit fails loudly instead of silently writing an entry the grader
# rejects. The brief asks for about twenty-five words; this line is 19, and
# the guard below keeps any future edit in the 10-30 word band.
MAX_CHARS = 160
MIN_WORDS = 10
MAX_WORDS = 30
BANNED_PATTERNS = (
    re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"),  # control characters
    re.compile(r"https?://"),                        # links: the line stands alone
    re.compile(r"[*#`_~]"),                         # markdown formatting
    re.compile(r"\[[^\]]*\]"),                      # stage directions like [sighs]
)


def validate(entry: str) -> None:
    """Reject any entry that breaks the brief's constraints, with a clear error."""
    if not entry or not entry.strip():
        raise ValueError("entry is empty or only whitespace: gate needs 1-160 characters")
    if not 1 <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} chars, outside the 1-{MAX_CHARS} gate"
        )
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be one line: it contains a newline")
    # One sentence: exactly one sentence-ending period, ignoring the
    # abbreviation in "3 a.m." (two periods that are not sentence ends).
    stripped = re.sub(r"\b[ap]\.m\.", "", entry, flags=re.IGNORECASE)
    if stripped.count(".") != 1 or not entry.endswith("."):
        raise ValueError("entry must be exactly one sentence ending in a period")
    words = len(entry.split())
    if not MIN_WORDS <= words <= MAX_WORDS:
        raise ValueError(
            f"entry is {words} words, outside the {MIN_WORDS}-{MAX_WORDS} band "
            "for the brief's about-twenty-five-words sentence"
        )
    for pattern in BANNED_PATTERNS:
        match = pattern.search(entry)
        if match:
            raise ValueError(
                f"entry contains a banned pattern {pattern.pattern!r}: {match.group(0)!r}"
            )


validate(ENTRY)


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    # Verify the write: read the file back, compare bytes, then compare the
    # sha256 digest of the read-back bytes against the expected digest, so a
    # partial write, encoding surprise, or one-byte corruption fails loudly
    # instead of submitting a corrupted entry.
    written = open(path, "rb").read()
    if written != ENTRY.encode("utf-8"):
        raise OSError(f"entry.txt at {path} does not match the entry")
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        raise OSError(
            f"entry.txt sha256 {digest} != expected {EXPECTED_SHA256}"
        )


if __name__ == "__main__":
    main()
