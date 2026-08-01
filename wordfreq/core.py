"""Tokenising and counting primitives for the wordfreq command."""

from __future__ import annotations

import re
from pathlib import Path

TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9']*")


def iter_tokens(text, min_length=1, ignore_case=True):
    """Yield tokens from text after case folding and length filtering."""
    for match in TOKEN_RE.finditer(text):
        token = match.group(0)
        if ignore_case:
            token = token.lower()
        if len(token) >= min_length:
            yield token


def read_text(path):
    """Read a file as UTF-8 and replace bytes that cannot be decoded."""
    return Path(path).read_text(encoding="utf-8", errors="replace")


class WordTally:
    """Count tokens and remember the position each one first appeared at."""

    def __init__(self):
        self.counts = {}
        self.first_seen = {}

    def add(self, token):
        """Count a single token."""
        if token not in self.counts:
            self.counts[token] = 0
            self.first_seen[token] = len(self.first_seen)
        self.counts[token] += 1

    def update(self, tokens):
        """Count every token from an iterable."""
        for token in tokens:
            self.add(token)

    def top(self, limit=None):
        """Return pairs sorted by count, breaking ties by first appearance."""
        ranked = sorted(
            self.counts.items(),
            key=lambda item: (-item[1], self.first_seen[item[0]]),
        )
        if limit is not None:
            return ranked[:limit]
        return ranked

    def total(self):
        """Return the number of tokens counted."""
        return sum(self.counts.values())

    def unique(self):
        """Return the number of distinct words."""
        return len(self.counts)


def tally_files(paths, min_length=1, ignore_case=True):
    """Count words across every path, in the order given."""
    tally = WordTally()
    for path in paths:
        tally.update(iter_tokens(read_text(path), min_length, ignore_case))
    return tally
