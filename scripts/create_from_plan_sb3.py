#!/usr/bin/env python
"""Create a basic .sb3 from a compact JSON plan."""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path


def md5ext(data: bytes, ext: str) -> tuple[str, str]:
    asset_id = hashlib.md5(data).hexdigest()
    return asset_id, f"{asset_id}.{ext}"


def literal(value, kind: str = "number") -> list:
    if kind == "text":
        return [1, [10, str(value)]]
    return [1, [4, str(value)]]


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


class Builder:
    def __init__(self) -> None:
        self.blocks: dict[str, dict] = {}
        self.counter = 0

    def new_id(self, prefix: str = "b") -> str:
        self.counter += 1
        return f"plan_{prefix}_{self.counter:04d}"

    def add(self, opcode: str, *, inputs=None, fields=None, mutation=None, top=False, x=80, y=80) -> str:
        block_id = self.new_id(opcode.replace("_", "-"))
        block = {
            "opcode": opcode,
            "next": None,
            "parent": None,
            "inputs": inputs or {},
            "fields": fields or {},
            "shadow": False,
            "topLevel": top,
        }
        if top:
            block["x"] = x
            block["y"] = y
        if mutation:
            block["mutation"] = mutation
        self.blocks[block_id] = block
        return block_id

    def chain(self, ids: list[str]) -> str | None:
        for current, nxt in zip(ids, ids[1:]):
            self.blocks[current]["next"] = nxt
            self.blocks[nxt]["parent"] = current
        return ids[0] if ids else None


def make_svg(color: str, label: str) -> bytes:
    safe_label = label.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96">
<circle cx="48" cy="48" r="38" fill="{color}" stroke="#333" stroke-width="4"/>
<text x="48" y="55" font-family="Arial, sans-serif" font-size="18" text-anchor="middle" fill="#222">{safe_label[:3]}</text>
</svg>""".encode("utf-8")


def make_backdrop(color: str) -> bytes:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360">
<rect width="480" height="360" fill="{color}"/>
</svg>""".encode("utf-8")


def make_costume(name: str, svg: bytes, center_x=48, center_y=48) -> tuple[dict, tuple[str, bytes]]:
    asset_id, md5 = md5ext(svg, "svg")
    return (
        {
            "assetId": asset_id,
            "name": name,
            "bitmapResolution": 1,
            "md5ext": md5,
            "dataFormat": "svg",
            "rotationCenterX": center_x,
            "rotationCenterY": center_y,
        },
        (md5, svg),
    )


def variable_map(sprite_plan: dict) -> dict[str, str]:
    variables = sprite_plan.get("variables", {})
    return {name: f"var_{name}" for name in variables}


def build_command(b: Builder, command: dict, variables: dict[str, str]) -> str:
    op = command.get("op")
    if op == "say":
        return b.add(
            "looks_sayforsecs",
            inputs={"MESSAGE": literal(command.get("message", ""), "text"), "SECS": literal(command.get("secs", 2))},
        )
    if op == "think":
        return b.add(
            "looks_thinkforsecs",
            inputs={"MESSAGE": literal(command.get("message", ""), "text"), "SECS": literal(command.get("secs", 2))},
        )
    if op == "move":
        return b.add("motion_movesteps", inputs={"STEPS": literal(command.get("steps", 10))})
    if op == "turn_right":
        return b.add("motion_turnright", inputs={"DEGREES": literal(command.get("degrees", 15))})
    if op == "turn_left":
        return b.add("motion_turnleft", inputs={"DEGREES": literal(command.get("degrees", 15))})
    if op == "wait":
        return b.add("control_wait", inputs={"DURATION": literal(command.get("secs", 1))})
    if op == "go_to_xy":
        return b.add("motion_gotoxy", inputs={"X": literal(command.get("x", 0)), "Y": literal(command.get("y", 0))})
    if op == "set_variable":
        name = command["name"]
        if name not in variables:
            raise ValueError(f"Variable not declared: {name}")
        return b.add(
            "data_setvariableto",
            fields={"VARIABLE": [name, variables[name]]},
            inputs={"VALUE": literal(command.get("value", 0))},
        )
    if op == "change_variable":
        name = command["name"]
        if name not in variables:
            raise ValueError(f"Variable not declared: {name}")
        return b.add(
            "data_changevariableby",
            fields={"VARIABLE": [name, variables[name]]},
            inputs={"VALUE": literal(command.get("value", 1))},
        )
    if op == "call_custom":
        return b.add("procedures_call", mutation=procedure_mutation(command["name"]))
    if op in {"repeat", "forever"}:
        sub_first = build_stack(b, command.get("blocks", []), variables)
        opcode = "control_repeat" if op == "repeat" else "control_forever"
        inputs = {"SUBSTACK": [2, sub_first]} if sub_first else {}
        if op == "repeat":
            inputs["TIMES"] = literal(command.get("times", 10))
        block_id = b.add(opcode, inputs=inputs)
        if sub_first:
            b.blocks[sub_first]["parent"] = block_id
        return block_id
    raise ValueError(f"Unsupported op: {op}")


def build_stack(b: Builder, commands: list[dict], variables: dict[str, str]) -> str | None:
    return b.chain([build_command(b, command, variables) for command in commands])


def build_script(b: Builder, script: dict, variables: dict[str, str], x: int, y: int) -> None:
    event = script.get("event", "green_flag")
    if event != "green_flag":
        raise ValueError(f"Unsupported event: {event}")
    event_id = b.add("event_whenflagclicked", top=True, x=x, y=y)
    first = build_stack(b, script.get("blocks", []), variables)
    if first:
        b.blocks[event_id]["next"] = first
        b.blocks[first]["parent"] = event_id


def build_custom_block(b: Builder, custom: dict, variables: dict[str, str], x: int, y: int) -> None:
    name = custom["name"]
    proto = b.add("procedures_prototype", mutation=procedure_mutation(name))
    b.blocks[proto]["shadow"] = True
    define = b.add("procedures_definition", inputs={"custom_block": [1, proto]}, top=True, x=x, y=y)
    b.blocks[proto]["parent"] = define
    first = build_stack(b, custom.get("blocks", []), variables)
    if first:
        b.blocks[define]["next"] = first
        b.blocks[first]["parent"] = define


def build_sprite(sprite_plan: dict, assets: dict[str, bytes], index: int) -> dict:
    b = Builder()
    variables = variable_map(sprite_plan)
    for i, script in enumerate(sprite_plan.get("scripts", [])):
        build_script(b, script, variables, 80, 80 + i * 180)
    for i, custom in enumerate(sprite_plan.get("custom_blocks", [])):
        build_custom_block(b, custom, variables, 380, 80 + i * 180)

    name = sprite_plan.get("name", f"角色{index}")
    color = sprite_plan.get("color", "#ffab19")
    costume, asset = make_costume(name, make_svg(color, name))
    assets[asset[0]] = asset[1]
    return {
        "isStage": False,
        "name": name,
        "variables": {var_id: [name, value] for name, value in sprite_plan.get("variables", {}).items() for var_id in [variables[name]]},
        "lists": {},
        "broadcasts": {},
        "blocks": b.blocks,
        "comments": {},
        "currentCostume": 0,
        "costumes": [costume],
        "sounds": [],
        "volume": 100,
        "layerOrder": index,
        "visible": True,
        "x": sprite_plan.get("x", 0),
        "y": sprite_plan.get("y", 0),
        "size": sprite_plan.get("size", 100),
        "direction": sprite_plan.get("direction", 90),
        "draggable": False,
        "rotationStyle": sprite_plan.get("rotationStyle", "all around"),
    }


def build_project(plan: dict) -> tuple[dict, dict[str, bytes]]:
    assets: dict[str, bytes] = {}
    backdrop_svg = make_backdrop(plan.get("stage", {}).get("color", "#ffffff"))
    backdrop, asset = make_costume("背景1", backdrop_svg, 240, 180)
    assets[asset[0]] = asset[1]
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
    sprites = [build_sprite(sprite, assets, i + 1) for i, sprite in enumerate(plan.get("sprites", []))]
    project = {
        "targets": [stage, *sprites],
        "monitors": [],
        "extensions": [],
        "meta": {"semver": "3.0.0", "vm": "0.2.0", "agent": "scraino-sb3-generator-plan"},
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


def write_sb3(plan: dict, output: Path) -> None:
    project, assets = build_project(plan)
    validate_project(project, set(assets))
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("project.json", json.dumps(project, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        for name, data in assets.items():
            z.writestr(name, data)
    print(f"Wrote: {output}")
    print(f"Sprites: {len(plan.get('sprites', []))}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a basic Scraino/Scratch .sb3 from a JSON plan.")
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    write_sb3(plan, args.output)


if __name__ == "__main__":
    main()
