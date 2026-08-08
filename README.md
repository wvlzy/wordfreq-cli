# wordfreq-cli

Count word frequencies across text files and print the top N with stable
ties. Ties are broken by first appearance, so the same input always produces
the same order.

## Quick start

    python -m wordfreq.cli notes/*.txt --top 20

Only the standard library is used. Run the command from the repository root,
or `pip install .` to get the `wordfreq` entry point on your PATH.

## Flags

| Flag | Default | Meaning |
| --- | --- | --- |
| `--top N` | `20` | Print at most N words. `0` prints every word. |
| `--min-length N` | `1` | Drop tokens shorter than N characters. |
| `--case-sensitive` | off | Count `SSH` and `ssh` as separate words. |
| `--json` | off | Emit a JSON object instead of the aligned table. |
| `-h`, `--help` | | Print usage and exit. |

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Every path was readable and output was printed. |
| `1` | At least one path was missing or not a regular file. |
| `2` | Invalid arguments, for example `--top -1`. |

## Sample

`notes/a.txt`:

    ssh key rotated for bastion host
    bastion host unreachable after key rotated

    $ python -m wordfreq.cli notes/a.txt --top 20
    key            2  16.7%
    rotated        2  16.7%
    bastion        2  16.7%
    host           2  16.7%
    ssh            1   8.3%
    for            1   8.3%
    unreachable    1   8.3%
    after          1   8.3%
    8 unique words, 12 tokens

## JSON output

    $ python -m wordfreq.cli notes/a.txt --top 1 --json
    {
      "total_tokens": 12,
      "unique_words": 8,
      "words": [
        {
          "word": "key",
          "count": 2
        }
      ]
    }

## Tests

    python -m unittest discover -s tests -v

Source: https://github.com/wvlzy/wordfreq-cli
