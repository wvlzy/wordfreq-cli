"""Command line front end for the wordfreq tool."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import tally_files


def build_parser():
    """Build the argparse parser used by the CLI and the tests."""
    parser = argparse.ArgumentParser(
        prog="wordfreq",
        description="Count words in text files and print the most common ones.",
    )
    parser.add_argument("paths", nargs="+", metavar="FILE", help="text files to read")
    parser.add_argument(
        "--top",
        type=int,
        default=20,
        metavar="N",
        help="print at most N words, 0 prints all (default: 20)",
    )
    parser.add_argument(
        "--min-length",
        type=int,
        default=1,
        metavar="N",
        help="ignore tokens shorter than N characters (default: 1)",
    )
    parser.add_argument(
        "--case-sensitive",
        action="store_true",
        help="keep original casing instead of folding to lower case",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="emit a JSON object instead of the aligned table",
    )
    return parser


def resolve_limit(value):
    """Turn the --top value into a slice limit, or None for everything."""
    if value <= 0:
        return None
    return value


def missing_paths(paths):
    """Return the paths that are not readable regular files."""
    return [path for path in paths if not Path(path).is_file()]


def render_table(rows, total, unique):
    """Render rows as an aligned table plus a summary line."""
    width = max((len(word) for word, _ in rows), default=0)
    lines = []
    for word, count in rows:
        share = (count / total * 100) if total else 0.0
        lines.append(f"{word:<{width}} {count:>4} {share:5.1f}%")
    lines.append(f"{unique} unique words, {total} tokens")
    return "\n".join(lines)


def render_json(rows, total, unique):
    """Render rows as a JSON document."""
    payload = {
        "total_tokens": total,
        "unique_words": unique,
        "words": [{"word": word, "count": count} for word, count in rows],
    }
    return json.dumps(payload, indent=2)


def main(argv=None):
    """Run the CLI and return the process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 0:
        parser.error("--top must be zero or greater")
    if args.min_length < 1:
        parser.error("--min-length must be at least 1")
    missing = missing_paths(args.paths)
    if missing:
        for path in missing:
            print(f"wordfreq: cannot read {path}", file=sys.stderr)
        return 1
    tally = tally_files(args.paths, args.min_length, not args.case_sensitive)
    rows = tally.top(resolve_limit(args.top))
    if args.as_json:
        print(render_json(rows, tally.total(), tally.unique()))
    else:
        print(render_table(rows, tally.total(), tally.unique()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
