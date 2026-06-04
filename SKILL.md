---
name: scraino-sb3-generator
description: Turn natural-language Scraino/Scratch project requests into real `.sb3` files using Python standard library only. Use when Codex or another agent must design a basic Scratch/Scraino project, generate a new `.sb3`, package `project.json` plus assets, create sprites/scripts/custom blocks, or validate an SB3 zip. For scratchblocks text/HTML lesson previews, prefer the Scraino lesson skills.
---

# Scraino SB3 Generator

Use this skill when the deliverable is an actual `.sb3` file that Scraino or Scratch can open. Scraino is installed at `C:\Program Files (x86)\Scraino`, but generation does not require launching Scraino.

The goal is to translate a natural-language classroom/project request into a new `.sb3`, not merely run one of the demo modes.

## Default Workflow

For clear single-project requests, do not read more references by default. Use this quick workflow.

Then:

1. Convert the request into a project spec: stage, sprites, scripts, variables/lists, custom blocks, and expected behavior.
2. Choose the lightest reliable generation route:
   - Plan route: for basic projects that fit `scripts/create_from_plan_sb3.py`.
   - Raw route: for tiny precise projects or extracted examples; write `project.json` plus assets, then run `scripts/pack_raw_sb3.py`.
   - Builder route: for projects with many blocks, loops, clones, lists, custom blocks, or repeated structure; create or patch a small Python builder in the user's workspace.
3. Generate the `.sb3` into the user's workspace.
4. Validate zip structure, `project.json`, assets, block references, and menu-shadow inputs unless the user explicitly asks to skip validation.

Do not only run a fixed demo unless the user asked for that exact demo.

## Reference Guide

Load references only when they fit the current task:

- `references/natural_language_to_sb3_workflow.md`: broad, ambiguous, or multi-mechanism requests that need planning.
- `references/interaction_exploration_patterns.md`: random packs, open-ended creative prompts, dialogue/sensing variety, or batch quality checks.
- `references/block_shapes_cheatsheet.md`: common fragile JSON shapes such as keyboard, touching-object, costume menus, clones, variables, and literal inputs.
- `references/sb3-format-notes.md`: raw `project.json` construction, damaged-project debugging, validation details, and GUI probe notes.
- `references/recursive_fractal_tree_case.md`: parameterized custom blocks, recursion, or pen/fractal classroom projects.
- `references/scraino_blocks_reference.md`: Scraino opcode capability map and technique prompts; search it before reading broadly.
- `references/scraino_block_inventory.json`: machine-readable opcode inventory; use `rg`, do not load wholesale.
- `references/extracted_sb3/README.md`: inspect a specific extracted example only when its mechanism matches the task.

## Behavior Sketch

For projects with multiple sprites, clones, collision, scoring, broadcasts, or start/run/end states, write a short Scratch-like behavior sketch before the Python builder. Keep it 20-60 lines and focused on events, conditions, loops, variables, and sprite responsibilities; it is a design aid, not a file to compile.

Example:

```text
stage:
  when flag clicked or space pressed:
    score = 0
    running = 1

player:
  forever:
    if running:
      if key up pressed: change y by 7
      if key down pressed: change y by -7

obstacle:
  forever:
    if running: create clone; wait random 1.2 to 2.0
  when clone starts:
    go to x 250, random y
    repeat until x < -250 or running = 0:
      change x by -5
      if touching player: running = 0
    if running: score += 1
    delete clone
```

## Token-Efficient Lookup

Prefer targeted lookup over reading whole examples:

- Use `rg -n "opcode|helper_name"` in `references/`, `scripts/`, or prior workspace builders before opening large files.
- Open only the small region around relevant matches. Avoid reading old multi-project generators from the top just to find one helper.
- For common fragile blocks such as keyboard, touching-object, costume menus, clones, variables, and literals, read `references/block_shapes_cheatsheet.md` first.
- Treat `references/scraino_block_inventory.json` as a grep target, not a file to load wholesale.
- Do not inspect `assets/scraino_gui/` or the full probe report unless the compact probe summary is not enough to fix an import error.

## Starting Points

Plan-based generation:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\scraino-sb3-generator"
python "$skillDir\scripts\create_from_plan_sb3.py" --plan ".\plan.json" --output ".\project.sb3"
```

Raw `project.json`/asset packaging:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\scraino-sb3-generator"
python "$skillDir\scripts\pack_raw_sb3.py" ".\raw_project_folder" --output ".\project.sb3"
```

Small demo generator:

```powershell
python "$skillDir\scripts\create_basic_sb3.py" --output ".\hello.sb3" --mode hello --say "你好，Scraino！"
python "$skillDir\scripts\create_basic_sb3.py" --output ".\custom_block_demo.sb3" --mode custom --say "我会使用自制积木"
```

Use `references/example_plan.json` as a compact plan example.
Use `references/block_shapes_cheatsheet.md` before searching large examples for common Scratch JSON shapes.

## Supported Plan Commands

`create_from_plan_sb3.py` supports:

- `say`, `think`
- `move`, `turn_right`, `turn_left`, `go_to_xy`
- `wait`
- `repeat`, `forever`
- `set_variable`, `change_variable`
- no-argument `call_custom` and custom block definitions

Patch the script when a project needs additional Scratch opcodes such as broadcasts, sensing, clones, sound, pen, lists, or richer operator expressions.

Prefer `pack_raw_sb3.py` over patching the plan script when the task is a one-off precise reconstruction and direct JSON is simpler. Prefer a custom workspace builder over raw JSON when there are enough repeated blocks that manual `next`/`parent`/input references become error-prone.

## SB3 Rules

Create a zip with `project.json` and every costume/backdrop asset named by its `md5ext`.

Use Scratch 3 target structure:

- stage target first
- sprite targets after stage
- root keys: `targets`, `monitors`, `extensions`, `meta`
- top-level starter blocks need `topLevel: true`, `x`, and `y`
- all `next`, `parent`, and input block references must resolve
- For Scraino compatibility, clear a list with `data_deleteoflist` and `INDEX: [1, [10, "all"]]` ("delete item all of list"). Do not use the newer `data_deletealloflist` opcode, which can cause Scraino to omit the containing script or custom-block definition.

Read `references/sb3-format-notes.md` when constructing or debugging block JSON manually.
Read `references/extracted_sb3/README.md` when inspecting example projects.

## Choosing This vs. Scratchblocks Skills

Use this skill for real `.sb3` files.

Use `scraino-generator` or `scraino-lesson-generator` when the user wants scratchblocks text, editable HTML previews, or PNG export of block images.

## Validation

After generating:

1. Open the `.sb3` as a zip.
2. Parse `project.json` as UTF-8 JSON.
3. Confirm all `md5ext` assets listed by costumes/backdrops exist in the zip.
4. Confirm all block references resolve.
5. Run the skill-local Scraino GUI/VM import probe during validation:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\scraino-sb3-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\scraino_gui_probe.py" ".\project.sb3" --no-screenshot --fail-on-error
```

The compact output is the main signal. `IMPORT OK` means Scraino's bundled VM accepted the project. `IMPORT FAIL` usually includes the schema path and message to fix, such as a specific block input that "should be array". Read `scraino_probe_summary.json` first; open `scraino_probe_report.json` only when the compact summary is not enough.

For detailed validation and probe behavior, read `references/sb3-format-notes.md`.

6. Keep outputs in the user's workspace, not inside the skill folder.

## Final Response

Reply in the user's language. Return the `.sb3` path, summarize behavior, name the plan/script used or changed, and state whether structural validation passed.
