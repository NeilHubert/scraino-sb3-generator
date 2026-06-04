#!/usr/bin/env python
"""Extract a .sb3 project into a readable reference folder."""

from __future__ import annotations

import argparse
import json
import shutil
import zipfile
from pathlib import Path


def safe_extract(zip_path: Path, output_dir: Path) -> None:
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as z:
        for info in z.infolist():
            dest = (output_dir / info.filename).resolve()
            if not str(dest).startswith(str(output_dir.resolve())):
                raise ValueError(f"Unsafe zip path: {info.filename}")
            if info.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(z.read(info.filename))

    project_path = output_dir / "project.json"
    project = json.loads(project_path.read_text(encoding="utf-8"))
    project_path.write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
    write_summary(project, output_dir / "SUMMARY.md", zip_path.name)


def write_summary(project: dict, output: Path, source_name: str) -> None:
    targets = project.get("targets", [])
    lines = [f"# Extracted SB3 Summary: {source_name}", ""]
    lines.append(f"- targets: `{len(targets)}`")
    lines.append(f"- extensions: `{project.get('extensions', [])}`")
    lines.append("")
    for target in targets:
        name = target.get("name")
        blocks = target.get("blocks", {})
        variables = [v[0] for v in target.get("variables", {}).values()]
        procedures = sorted(
            b.get("mutation", {}).get("proccode", "")
            for b in blocks.values()
            if b.get("opcode") == "procedures_prototype"
        )
        lines.extend(
            [
                f"## {'Stage' if target.get('isStage') else 'Sprite'}: {name}",
                "",
                f"- blocks: `{len(blocks)}`",
                f"- variables: `{', '.join(variables) if variables else '(none)'}`",
                f"- custom blocks: `{', '.join(p for p in procedures if p) if procedures else '(none)'}`",
                "",
            ]
        )
        opcodes: dict[str, int] = {}
        for block in blocks.values():
            opcode = block.get("opcode", "")
            opcodes[opcode] = opcodes.get(opcode, 0) + 1
        for opcode, count in sorted(opcodes.items(), key=lambda item: (-item[1], item[0]))[:20]:
            lines.append(f"- `{opcode}`: {count}")
        lines.append("")
    lines.append("Read `project.json` for the full block graph.")
    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract .sb3 to a readable folder.")
    parser.add_argument("sb3", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    safe_extract(args.sb3, args.output_dir)
    print(f"Extracted {args.sb3} -> {args.output_dir}")


if __name__ == "__main__":
    main()
