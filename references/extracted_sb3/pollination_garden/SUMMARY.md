# 授粉花园

Source `.sb3`: `assets/examples/pollination_garden.sb3`

## Behavior

花朵克隆生成不同颜色和位置，蜜蜂克隆在花园里随机滑行，形成简洁但完整的生态小场景。

## Techniques

clones, glide motion, costume assets, random placement, layered actors

## Targets

- Stage: 0 blocks, 1 costumes, 0 variables, 0 lists
- 花朵: 16 blocks, 3 costumes, 0 variables, 0 lists
- 蜜蜂: 18 blocks, 1 costumes, 0 variables, 0 lists

## Extensions

none

## Common Opcodes

- `operator_random`: 10
- `control_create_clone_of`: 2
- `control_create_clone_of_menu`: 2
- `control_repeat`: 2
- `control_start_as_clone`: 2
- `event_whenflagclicked`: 2
- `looks_hide`: 2
- `looks_setsizeto`: 2
- `looks_show`: 2
- `motion_gotoxy`: 2
- `control_forever`: 1
- `looks_costume`: 1
- `looks_seteffectto`: 1
- `looks_switchcostumeto`: 1
- `motion_glidesecstoxy`: 1
- `motion_turnright`: 1

## Compatibility Notes

- This folder is an extracted copy of the compressed `.sb3`; keep the `.sb3` in `assets/examples/` as the runnable example.
- When reusing these patterns, preserve Scratch/Scraino shadow menu blocks for dropdown-like inputs.
- Prefer this as a reasoning example, not a fixed template.
