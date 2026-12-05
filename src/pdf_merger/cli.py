import argparse
import re
import sys
from pathlib import Path

from pdf_merger.merger import merge_pdfs

SPEC_PATTERN = re.compile(r"^(?P<path>.+):\[(?P<start>\d+)-(?P<end>\d+)\]$")

def parse_file_range(value: str) -> tuple[Path, int, int]:
    """Parse 'filename:[int1-int2]' into (Path, start, end)."""
    match = SPEC_PATTERN.match(value)
    if not match:
        raise argparse.ArgumentTypeError(
            f"'{value}' much match format 'filename:[start-end]'"
        )

    filepath = Path(match.group("path"))
    start = int(match.group("start"))
    end = int(match.group("end"))

    if start < 1 or start > end:
        raise argparse.ArgumentTypeError(
            f"Invalid range: [{start}-{end}] for '{filepath}': must be >= 1 and <= end"
        )

    return filepath, start, end 

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="merge",
        description="A CLI tool that merges and slices local PDFs"
    )

    parser.add_argument(
        "files",
        nargs="*",
        type=parse_file_range,
        metavar="FILE[:[START-END]]",
        help="Input PDF and optional 1-indexed inclusive page range (e.g., 'doc.pdf:[1-3]')",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("merged.pdf"),
        help="Output PDF path (default: merge.pdf)",
    )

    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="Overwrite the output file if it already exists"
    )

    return parser

def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.files:
        parser.print_help()
        return 0

    try:
        output_path = merge_pdfs(args.files, output=args.output, force=args.force)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Merged Into: {output_path}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())