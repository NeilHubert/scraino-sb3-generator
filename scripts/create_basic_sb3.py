#!/usr/bin/env python
"""Create simple Scraino/Scratch 3 .sb3 files with Python standard library only."""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path


def md5ext(data: bytes, ext: str) -> tuple[str, str]:
    asset_id = hashlib.md5(data).hexdigest()
    return asset_id, f"{asset_id}.{ext}"


def block(opcode: str, *, next_id=None, parent=None, inputs=None, fields=None, top=False, x=80, y=80, mutation=None):
    item = {
        "opcode": opcode,
        "next": next_id,
        "parent": parent,
        "inputs": inputs or {},
        "fields": fields or {},
        "shadow": False,
        "topLevel": top,
    }
    if top:
        item["x"] = x
        item["y"] = y
    if mutation:
        item["mutation"] = mutation
    return item


def chain(blocks: dict[str, dict], ids: list[str]) -> None:
    for current, nxt in zip(ids, ids[1:]):
        blocks[current]["next"] = nxt
        blocks[nxt]["parent"] = current


def make_assets() -> tuple[dict[str, bytes], dict, dict]:
    stage_svg = b"""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360"><rect width="480" height="360" fill="#ffffff"/><path d="M0 290H480" stroke="#ddd" stroke-width="4"/></svg>"""
    sprite_svg = b"""<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96"><circle cx="48" cy="48" r="38" fill="#ffab19" stroke="#d88700" stroke-width="6"/><circle cx="36" cy="38" r="5" fill="#333"/><circle cx="60" cy="38" r="5" fill="#333"/><path d="M32 58Q48 72 64 58" fill="none" stroke="#333" stroke-width="5" stroke-linecap="round"/></svg>"""
    backdrop_id, backdrop_md5 = md5ext(stage_svg, "svg")
    sprite_id, sprite_md5 = md5ext(sprite_svg, "svg")
    assets = {backdrop_md5: stage_svg, sprite_md5: sprite_svg}
    backdrop = {
        "assetId": backdrop_id,
        "name": "背景1",
        "md5ext": backdrop_md5,
        "dataFormat": "svg",
        "rotationCenterX": 240,
        "rotationCenterY": 180,
    }
    costume = {
        "assetId": sprite_id,
        "name": "角色1",
        "bitmapResolution": 1,
        "md5ext": sprite_md5,
        "dataFormat": "svg",
        "rotationCenterX": 48,
        "rotationCenterY": 48,
    }
    return assets, backdrop, costume


def procedure_mutation(name: str) -> dict:
    return {
        "tagName": "mutation",
        "children": [],
        "proccode": name,
        "argumentids": "[]",
        "argumentnames": "[]",
        "argumentdefaults": "[]",
        "warp": "false",
    }


def make_sprite_blocks(mode: str, say_text: str, steps: int) -> dict[str, dict]:
    blocks: dict[str, dict] = {}

    blocks["event_start"] = block("event_whenflagclicked", top=True, x=80, y=80)

    if mode == "hello":
        blocks["say"] = block(
            "looks_sayforsecs",
            inputs={"MESSAGE": [1, [10, say_text]], "SECS": [1, [4, "2"]]},
        )
        chain(blocks, ["event_start", "say"])
        return blocks

    if mode == "move":
        blocks["move"] = block("motion_movesteps", inputs={"STEPS": [1, [4, str(steps)]]})
        blocks["turn"] = block("motion_turnright", inputs={"DEGREES": [1, [4, "15"]]})
        blocks["say"] = block(
            "looks_sayforsecs",
            inputs={"MESSAGE": [1, [10, say_text]], "SECS": [1, [4, "1"]]},
        )
        chain(blocks, ["event_start", "say", "move", "turn"])
        return blocks

    if mode == "custom":
        blocks["call"] = block("procedures_call", mutation=procedure_mutation("问好"))
        chain(blocks, ["event_start", "call"])
        blocks["proto"] = block(
            "procedures_prototype",
            mutation=procedure_mutation("问好"),
        )
        blocks["proto"]["shadow"] = True
        blocks["define"] = block(
            "procedures_definition",
            inputs={"custom_block": [1, "proto"]},
            top=True,
            x=360,
            y=80,
        )
        blocks["proto"]["parent"] = "define"
        blocks["say"] = block(
            "looks_sayforsecs",
            parent="define",
            inputs={"MESSAGE": [1, [10, say_text]], "SECS": [1, [4, "2"]]},
        )
        blocks["define"]["next"] = "say"
        return blocks

    raise ValueError(f"Unknown mode: {mode}")


def make_project(mode: str, title: str, say_text: str, steps: int) -> tuple[dict, dict[str, bytes]]:
    assets, backdrop, costume = make_assets()
    stage = {
        "isStage": True,
        "name": "Stage",
        "variables": {},
        "lists": {},
        "broadcasts": {},
        "blocks": {},
        "comments": {},
        "currentCostume": 0,
        "costumes": [backdrop],
        "sounds": [],
        "volume": 100,
        "layerOrder": 0,
        "tempo": 60,
        "videoTransparency": 50,
        "videoState": "on",
        "textToSpeechLanguage": None,
    }
    sprite = {
        "isStage": False,
        "name": title or "角色1",
        "variables": {},
        "lists": {},
        "broadcasts": {},
        "blocks": make_sprite_blocks(mode, say_text, steps),
        "comments": {},
        "currentCostume": 0,
        "costumes": [costume],
        "sounds": [],
        "volume": 100,
        "layerOrder": 1,
        "visible": True,
        "x": 0,
        "y": 0,
        "size": 100,
        "direction": 90,
        "draggable": False,
        "rotationStyle": "all around",
    }
    project = {
        "targets": [stage, sprite],
        "monitors": [],
        "extensions": [],
        "meta": {
            "semver": "3.0.0",
            "vm": "0.2.0",
            "agent": "scraino-sb3-generator",
        },
    }
    return project, assets


def validate_project(project: dict, asset_names: set[str]) -> None:
    targets = project.get("targets")
    if not targets or not targets[0].get("isStage"):
        raise ValueError("Stage target must be first")

    for target in targets:
        blocks = target.get("blocks", {})
        for costume in target.get("costumes", []):
            md5ext = costume.get("md5ext")
            if md5ext not in asset_names:
                raise ValueError(f"Missing asset referenced by costume: {md5ext}")
        for block_id, item in blocks.items():
            for key in ("next", "parent"):
                ref = item.get(key)
                if ref is not None and ref not in blocks:
                    raise ValueError(f"Missing block reference {block_id}.{key}->{ref}")
            for input_value in item.get("inputs", {}).values():
                if isinstance(input_value, list):
                    for part in input_value[1:]:
                        if isinstance(part, str) and part not in blocks:
                            raise ValueError(f"Missing input block reference: {part}")


def write_sb3(output: Path, mode: str, title: str, say_text: str, steps: int) -> None:
    project, assets = make_project(mode, title, say_text, steps)
    validate_project(project, set(assets))
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("project.json", json.dumps(project, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        for name, data in assets.items():
            z.writestr(name, data)
    print(f"Wrote: {output}")
    print(f"Mode: {mode}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a simple Scraino/Scratch 3 .sb3 file.")
    parser.add_argument("--output", type=Path, default=Path.cwd() / "ai_generated_scraino_demo.sb3")
    parser.add_argument("--mode", choices=["hello", "move", "custom"], default="hello")
    parser.add_argument("--title", default="AI示例")
    parser.add_argument("--say", default="你好，Scraino！")
    parser.add_argument("--steps", type=int, default=10)
    args = parser.parse_args()
    write_sb3(args.output, args.mode, args.title, args.say, args.steps)


if __name__ == "__main__":
    main()
