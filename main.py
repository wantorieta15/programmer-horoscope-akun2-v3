#!/usr/bin/env python3
"""Funniest One-Line Programmer Horoscope -- Akun 2 v3.

One-line entry for @wantorieta15: a Taurus forecast of a calm Friday
deploy that ends with the author's own test suite filing a formal
complaint against them, in writing, at 4:59 p.m. Pure standard
library; no network, no dependencies, nothing read from outside.
"""

import hashlib
import os
import sys
from pathlib import Path

# Named parts of the entry, in order. The dash fragment is the single
# em-dash character U+2014, written as an escape.
PARTS = {
    "sign": "Taurus",
    "promise": "Venus promises a calm deploy this Friday",
    "dash": "\u2014",
    "twist": "at 4:59 p.m. your own test suite files a formal complaint against you, in writing.",
}

EXPECTED_CHARS = 133
EXPECTED_SHA256 = "1554c1be43492c3e5675d1ceb422752c3571fecf73ec794655c8d330aba53f15"
CHAR_LIMIT = 159
FILENAME = "entry.txt"
DEFAULT_DIR = "/output"
FILE_MODE = 0o644


class Entry:
    """Holds the entry parts and renders them into one line."""

    def __init__(self, parts):
        self.parts = dict(parts)

    def render(self):
        sign = self.parts["sign"]
        promise = self.parts["promise"]
        dash = self.parts["dash"]
        twist = self.parts["twist"]
        return "%s: %s %s %s" % (sign, promise, dash, twist)


class Gate:
    """Checks a rendered line against the competition rules."""

    def __init__(self, expected_chars, expected_sha256, char_limit):
        self.expected_chars = expected_chars
        self.expected_sha256 = expected_sha256
        self.char_limit = char_limit

    def validate(self, line):
        if line != line.strip() or not line:
            raise ValueError("entry must be one non-blank line")
        if "\n" in line or "\r" in line:
            raise ValueError("entry must not contain a newline")
        if len(line) > self.char_limit:
            raise ValueError("entry exceeds the %d-character gate" % self.char_limit)
        if len(line) != self.expected_chars:
            raise ValueError("entry is %d chars, expected %d" % (len(line), self.expected_chars))
        digest = hashlib.sha256((line + "\n").encode("utf-8")).hexdigest()
        if digest != self.expected_sha256:
            raise ValueError("entry digest mismatch: %s" % digest)
        return line


class Scribe:
    """Writes the validated line to the output directory."""

    def __init__(self, filename, default_dir, file_mode):
        self.filename = filename
        self.default_dir = default_dir
        self.file_mode = file_mode

    def target_dir(self):
        return os.environ.get("MAKEFUN_OUTPUT_DIR") or self.default_dir

    def write(self, line):
        out_dir = Path(self.target_dir())
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / self.filename
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
        os.chmod(path, self.file_mode)
        return path


def run():
    entry = Entry(PARTS)
    line = entry.render()
    gate = Gate(EXPECTED_CHARS, EXPECTED_SHA256, CHAR_LIMIT)
    gate.validate(line)
    scribe = Scribe(FILENAME, DEFAULT_DIR, FILE_MODE)
    path = scribe.write(line)
    sys.stdout.write("wrote %s (%d chars)\n" % (path, len(line)))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
