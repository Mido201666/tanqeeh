"""Command line interface: `tanqeeh "نص"` or `echo "نص" | tanqeeh`."""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .core import normalize, slugify


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tanqeeh", description="Normalize Arabic text (تنقيح النص العربي)."
    )
    parser.add_argument("text", nargs="?", help="Text to process; reads stdin if omitted.")
    parser.add_argument("--slug", action="store_true", help="Output a URL slug instead.")
    parser.add_argument("--digits", choices=["western", "arabic"], help="Convert digits.")
    parser.add_argument("--keep-tashkeel", action="store_true", help="Keep diacritics.")
    parser.add_argument("--search", action="store_true",
                        help="Aggressive mode for search (also folds hamza and ة).")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    text = args.text if args.text is not None else sys.stdin.read()

    if args.slug:
        print(slugify(text))
        return 0

    print(normalize(
        text,
        tashkeel=not args.keep_tashkeel,
        hamza=args.search,
        teh_marbuta=args.search,
        digits=args.digits,
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
