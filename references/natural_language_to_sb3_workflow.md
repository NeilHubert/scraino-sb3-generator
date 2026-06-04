# Natural Language to SB3 Workflow

Use this workflow when a user describes an arbitrary basic Scraino/Scratch project in natural language.

For clear single-project requests with an obvious route, use the quick workflow in `SKILL.md` and skip this file. Load this workflow when the request is broad, ambiguous, batch-oriented, exploratory, or when choosing between several implementation mechanisms matters.

## Goal

Produce a real `.sb3` file that Scraino or Scratch can open. Do not merely return scratchblocks text or run a fixed demo mode unless the user's request exactly matches it.

## Steps

1. Restate the project as a short behavior spec: sprites, backdrop, variables/lists, events, scripts, custom blocks, and expected classroom purpose.
2. Explore before choosing an implementation. For nontrivial projects, sketch two to four possible mechanisms or combinations, such as clone simulation, pen/procedure drawing, mouse/keyboard sensing, list memory, broadcasts/backdrop phases, sound/music feedback, mathematical motion, or asset-driven sprites. These are candidates, not a checklist.
3. Use references as starting points, not limits. For common fragile block shapes, read `block_shapes_cheatsheet.md` before opening large examples. Use `rg -n` to locate exact opcodes or helpers and read only nearby lines. Check `scraino_blocks_reference.md`, `scraino_block_inventory.json`, bundled example `.sb3` files, previous working projects, or web Scratch examples only when the concept needs inspiration or an unfamiliar block shape. For classic projects or algorithms, search existing Scratch/Scraino implementations first.
4. Choose the implementation that best fits the concept and Scraino reliability. It may combine several techniques if each has a clear job.
5. Decide whether the request is:
   - simple enough for `scripts/create_from_plan_sb3.py`
   - small or exact enough that direct `project.json` plus assets is clearer, followed by `scripts/pack_raw_sb3.py`
   - close to a demo in `scripts/create_basic_sb3.py`
   - custom enough to require patching or writing a small builder script in the user's workspace
6. Prefer a plan JSON for basic projects. Generate a small plan file in the user's workspace, then run `create_from_plan_sb3.py`.
7. For unsupported blocks, choose deliberately:
   - Use raw JSON for tiny precise reconstructions, especially when copying a known-good block shape.
   - Use a Python builder when repeated blocks, variables, lists, clones, or custom blocks would make raw `next`/`parent` references fragile.
   - Do not use a narrow template as the source of the idea.
8. Generate the `.sb3` into the user's workspace.
9. Validate the zip, `project.json`, assets, block references, and menu-shadow inputs unless the user explicitly asks not to check.
10. Run `scripts/scraino_gui_probe.py` after structural validation. It uses the skill-local Scraino GUI extract and should stay a validation-only gate: treat its compact `IMPORT OK` / `IMPORT FAIL` output as the signal, then inspect `scraino_probe_summary.json` before reading the larger report.

## Behavior Spec Template

```text
Project:
- Title:
- Stage/backdrop:
- Sprites:
- Variables/lists:

Scripts:
- Event:
- Blocks:
- Custom blocks:

Output:
- .sb3 path:
```

## Route Planning Notes

- Use the plan route only when the project fits the supported plan commands in `SKILL.md`.
- Use the raw route for tiny exact projects, extracted examples, or damaged-project debugging.
- Use a Python builder when repeated blocks, variables, lists, clones, custom blocks, or generated structures would make raw JSON fragile.
- For multi-sprite, clone, collision, scoring, broadcast, or stateful projects, first write a 20-60 line Scratch-like behavior sketch that names events, conditions, loops, variables, and sprite responsibilities.
- Keep builders thin: block creation/chaining, literal input wrapping, shadow menu helpers, asset `md5ext`, and validation. Do not let a builder template decide the project concept.
- For pen/fractal/custom-block projects, read `recursive_fractal_tree_case.md`.
- For random packs and open-ended variety, read `interaction_exploration_patterns.md`.

## Important Constraints

- `.sb3` is a zip: `project.json` plus every asset file named by `md5ext`.
- Every `next`, `parent`, and input block reference must resolve.
- Dropdown-like inputs often need shadow menu blocks; check `block_shapes_cheatsheet.md`.
- Use stable Scratch 3 opcodes before Scraino-specific extensions.
- Use `scraino-generator` or `scraino-lesson-generator` instead when the deliverable is text blocks, HTML preview, or PNG export rather than a real `.sb3`.
