# SB3 Format Notes

`.sb3` files are zip archives. The core file is `project.json`; costumes, backdrops, and sounds are stored beside it using each asset's `md5ext` filename.

## Minimal Project Shape

Project root:

- `targets`: stage first, then sprites
- `monitors`: usually `[]`
- `extensions`: usually `[]` for basic Scratch projects
- `meta`: include `semver`, `vm`, and optional generator marker

Targets:

- Stage target: `isStage: true`, `name: "Stage"`, `blocks: {}`, `costumes: [backdrop]`
- Sprite target: `isStage: false`, position fields, `blocks`, `costumes`

Blocks:

- `topLevel: true` starter blocks need `x` and `y`
- `next` points to the next block id or `null`
- `parent` points to the containing/previous block id or `null`
- Inputs can contain literals such as `[1, [10, "text"]]` or block references such as `[2, "block_id"]`

Parameterized custom blocks:

- `procedures_definition` contains input `custom_block: [1, prototype_id]`
- `procedures_prototype` has `shadow: true`, parent set to the definition id, and a `mutation` with `proccode`, `argumentids`, `argumentnames`, `argumentdefaults`, and `warp`
- each prototype argument input maps an argument id to an `argument_reporter_string_number` shadow block
- each `procedures_call` repeats the same `proccode` and `argumentids`; call inputs use those argument ids as keys
- reporter blocks used inside expressions should have `shadow: false`; prototype reporter placeholders should have `shadow: true`
- custom-block call numeric/text shadows often use `[10, ""]`; arithmetic blocks use numeric shadows such as `[4, ""]`

## Common Built-In Opcodes

- `event_whenflagclicked`
- `looks_sayforsecs`
- `motion_movesteps`
- `motion_turnright`
- `control_repeat`
- `control_forever`
- `procedures_definition`
- `procedures_prototype`
- `procedures_call`

## Validation Checklist

- Zip opens and contains `project.json`.
- JSON parses as UTF-8.
- Every `md5ext` referenced by costumes exists in the zip.
- Every block id referenced by `next`, `parent`, and block inputs exists.
- Common dropdown inputs such as costume, clone target, touching object, sound, key reporter, and video toggle use their exported shadow menu blocks.
- SVG assets parse as XML.

## Scraino Compatibility Lessons

- Prefer compact Scratch-native projects over large pre-rendered assets. Scraino has been happier with a small number of SVG assets, normal sprites, and real Scratch blocks than with many frame costumes or thousands of generated blocks.
- Use blocks that really exist in Scraino's toolbox before relying on guessed or bundle-only blocks. Search `scraino_blocks_reference.md` or `scraino_block_inventory.json` when unsure.
- To clear a list, use `data_deleteoflist` with `INDEX: [1, [10, "all"]]`. Scraino's older Scratch runtime may drop scripts containing the newer `data_deletealloflist` opcode.
- Python scripts are reliability tools, not imagination engines. Use them to package assets, generate repeated block references, compute `md5ext`, build shadow menu inputs, and validate structure.
- Treat dropdown-like inputs as real menu shadow blocks. For example, `looks_switchcostumeto` should point to `looks_costume`, and `control_create_clone_of` should point to `control_create_clone_of_menu`.
- For pen-art, fractals, turtle drawings, and classroom demos, keep the algorithm visible with simple assets, runtime pen blocks, loops, custom blocks, and parameters. Read `recursive_fractal_tree_case.md` for parameterized custom-block details.

## GUI Import Probe

Run the skill-local Scraino GUI/VM import probe after structural validation:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\scraino-sb3-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\scraino_gui_probe.py" ".\project.sb3" --no-screenshot --fail-on-error
```

The compact output is the main signal:

- `IMPORT OK`: Scraino's bundled VM accepted the project.
- `IMPORT FAIL`: read `scraino_probe_summary.json` first. Open `scraino_probe_report.json` only when the compact summary is not enough.

Treat this as a validation-only tool. Do not inspect `assets/scraino_gui/`, bundled GUI JavaScript, or the full generated report unless needed to fix an import error.

## Generation Routes

There are three reliable routes. Choose the smallest one that fits the job:

- Plan route: write a compact plan and run `scripts/create_from_plan_sb3.py`. Best for ordinary beginner projects that use supported commands.
- Raw route: write `project.json` plus assets directly, then run `scripts/pack_raw_sb3.py`. Best for tiny exact projects, extracted examples, and debugging.
- Builder route: write a small Python builder in the workspace. Best when repeated blocks, clones, lists, variables, custom blocks, or generated structures make raw JSON fragile.

Python should reduce serialization errors. It should not replace project design.
