import argparse
import subprocess
import sys
from pathlib import Path

from .parsers import ParseError, parse_file
from .renderer import write_reader


def default_output_path(input_path, out_dir=None):
    input_path = Path(input_path)
    directory = Path(out_dir).expanduser() if out_dir else input_path.parent
    return directory / f"{input_path.stem}-scan-read.html"


def open_file(path):
    subprocess.run(["open", str(path)], check=False)


def build_arg_parser():
    parser = argparse.ArgumentParser(
        prog="scan-read",
        description="Build an offline speed-reading HTML reader from txt, md, or pdf files.",
    )
    parser.add_argument("input", help="Path to a .txt, .md, or .pdf file.")
    parser.add_argument("--out", help="Output directory. Defaults to the input file directory.")
    parser.add_argument("--title", help="Override the detected book title.")
    parser.add_argument("--no-open", action="store_true", help="Do not automatically open the generated HTML.")
    return parser


def main(argv=None):
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    input_path = Path(args.input).expanduser()

    if not input_path.exists():
        parser.error(f"Input file does not exist: {input_path}")
    if not input_path.is_file():
        parser.error(f"Input path is not a file: {input_path}")

    try:
        book = parse_file(input_path, title=args.title)
        output_path = write_reader(book, default_output_path(input_path, args.out))
    except ParseError as error:
        print(f"scan-read: {error}", file=sys.stderr)
        return 2

    print(output_path)
    if not args.no_open:
        open_file(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
