#!/usr/bin/env python
"""Pack a raw SB3 folder containing project.json plus referenced assets."""

from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree


MENU_INPUTS = {
    ("looks_switchcostumeto", "COSTUME"): "looks_costume",
    ("looks_switchbackdropto", "BACKDROP"): "looks_backdrops",
    ("looks_switchbackdroptoandwait", "BACKDROP"): "looks_backdrops",
    ("control_create_clone_of", "CLONE_OPTION"): "control_create_clone_of_menu",
    ("sensing_keypressed", "KEY_OPTION"): "sensing_keyoptions",
    ("sensing_touchingobject", "TOUCHINGOBJECTMENU"): "sensing_touchingobjectmenu",
    ("sensing_distanceto", "DISTANCETOMENU"): "sensing_distancetomenu",
    ("motion_goto", "TO"): "motion_goto_menu",
    ("motion_glideto", "TO"): "motion_glideto_menu",
    ("motion_pointtowards", "TOWARDS"): "motion_pointtowards_menu",
    ("sound_play", "SOUND_MENU"): "sound_sounds_menu",
    ("sound_playuntildone", "SOUND_MENU"): "sound_sounds_menu",
    ("videoSensing_videoToggle", "VIDEO_STATE"): "videoSensing_menu_VIDEO_STATE",
}


def referenced_assets(project: dict) -> set[str]:
    assets: set[str] = set()
    for target in project.get("targets", []):
        for group in ("costumes", "sounds"):
            for asset in target.get(group, []):
                md5ext = asset.get("md5ext")
                if md5ext:
                    assets.add(md5ext)
    return assets


def validate_project(project: dict, source_dir: Path) -> set[str]:
    targets = project.get("targets")
    if not targets or not targets[0].get("isStage"):
        raise ValueError("Stage target must be first")

    assets = referenced_assets(project)
    for asset_name in assets:
        asset_path = source_dir / asset_name
        if not asset_path.is_file():
            raise ValueError(f"Missing referenced asset: {asset_name}")
        if asset_name.lower().endswith(".svg"):
            ElementTree.fromstring(asset_path.read_bytes())

    for target in targets:
        blocks = target.get("blocks", {})
        for block_id, item in blocks.items():
            for key in ("next", "parent"):
                ref = item.get(key)
                if ref is not None and ref not in blocks:
                    raise ValueError(f"Missing block reference {block_id}.{key}->{ref}")
            for input_name, value in item.get("inputs", {}).items():
                if not isinstance(value, list):
                    continue
                for part in value[1:]:
                    if isinstance(part, str) and part not in blocks:
                        raise ValueError(f"Missing input block reference {block_id}.{input_name}->{part}")
                expected = MENU_INPUTS.get((item.get("opcode"), input_name))
                if expected and len(value) > 1 and isinstance(value[1], str):
                    actual = blocks.get(value[1], {}).get("opcode")
                    if actual != expected:
                        raise ValueError(f"{block_id}.{input_name} should use {expected}, got {actual}")
    return assets


def pack_raw_sb3(source_dir: Path, output: Path) -> None:
    project_path = source_dir / "project.json"
    if not project_path.is_file():
        raise FileNotFoundError(f"Missing project.json in {source_dir}")

    project = json.loads(project_path.read_text(encoding="utf-8"))
    assets = validate_project(project, source_dir)

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("project.json", json.dumps(project, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        for asset_name in sorted(assets):
            zf.write(source_dir / asset_name, asset_name)
    print(f"Wrote: {output}")
    print(f"Assets: {len(assets)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pack a raw project.json/assets folder into an .sb3 file.")
    parser.add_argument("source_dir", type=Path, help="Folder containing project.json and md5ext-named assets")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    pack_raw_sb3(args.source_dir, args.output)


if __name__ == "__main__":
    main()
