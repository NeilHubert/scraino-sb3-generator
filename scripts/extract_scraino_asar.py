#!/usr/bin/env python
"""Extract Scraino's renderer/scratch3 files from app.asar.

This avoids depending on npm's asar CLI. It implements the small part of the
asar format we need: read the JSON header, then copy file payloads by offset.
"""

from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path


DEFAULT_ASAR = Path(r"C:\Program Files (x86)\Scraino\resources\app.asar")
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "scraino_gui"


def read_header(asar: Path) -> tuple[dict, int]:
    with asar.open("rb") as f:
        prefix = f.read(16)
        if len(prefix) != 16:
            raise ValueError("ASAR header is too short")
        _, header_size, _, json_size = struct.unpack("<IIII", prefix)
        raw = f.read(json_size)
    header = json.loads(raw.decode("utf-8"))
    # File offsets are relative to the payload start, which is aligned to 4.
    payload_start = 16 + ((json_size + 3) // 4 * 4)
    # Some asar readers use header_size for the same alignment. Keep a sanity check.
    if payload_start > 16 + header_size:
        raise ValueError("Computed ASAR payload start exceeds header size")
    return header, payload_start


def walk_files(node: dict, parts: tuple[str, ...] = ()):
    for name, child in node.get("files", {}).items():
        child_parts = (*parts, name)
        if "files" in child:
            yield from walk_files(child, child_parts)
        elif "offset" in child and "size" in child:
            yield child_parts, child


def extract_subset(asar: Path, output: Path, prefix: str) -> int:
    header, payload_start = read_header(asar)
    prefix_parts = tuple(part for part in prefix.replace("\\", "/").split("/") if part)
    output.mkdir(parents=True, exist_ok=True)
    count = 0
    with asar.open("rb") as f:
        for parts, entry in walk_files(header):
            if prefix_parts and parts[: len(prefix_parts)] != prefix_parts:
                continue
            rel = Path(*parts)
            target = output / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            f.seek(payload_start + int(entry["offset"]))
            target.write_bytes(f.read(int(entry["size"])))
            count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract Scraino renderer files from app.asar.")
    parser.add_argument("--asar", type=Path, default=DEFAULT_ASAR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--prefix", default="renderer/scratch3")
    args = parser.parse_args()
    count = extract_subset(args.asar, args.output, args.prefix)
    print(f"Extracted {count} files to {args.output}")


if __name__ == "__main__":
    main()
