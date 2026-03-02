from __future__ import annotations

import argparse
from collections.abc import Iterator


def stream_file_lines(path: str) -> Iterator[str]:
    with open(path, "r", encoding="utf-8", errors="replace") as file_obj:
        for line in file_obj:
            yield line


def analyze_stream(lines: Iterator[str]) -> tuple[str, str, str]:
    line_count = 0
    word_count = 0
    char_count = 0

    for line in lines:
        line_count += 1
        word_count += len(line.split())
        char_count += len(line)

    return str(line_count), str(word_count), str(char_count)


def format_output(values: tuple[str, str, str]) -> str:
    return ",".join(values)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Stream a text file, analyze it, and print three values.",
    )
    parser.add_argument("input_file", help="Path to the input text file.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    lines = stream_file_lines(args.input_file)
    values = analyze_stream(lines)
    print(format_output(values))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
