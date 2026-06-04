# 星座观测台（运行时随机亮星 + 延迟连线）

Source `.sb3`: `assets/examples/constellation_observatory_reveal.sb3`

## Behavior

小星星以克隆铺底；亮星每次绿旗运行时围绕星座骨架随机生成位置、大小、亮度，并把坐标写入列表；画笔等待亮星出现后从同一份坐标列表读点连线。

## Techniques

clones, pen, runtime randomized anchors, coordinate lists, delayed reveal, looks effects

## Targets

- Stage: 0 blocks, 1 costumes, 0 variables, 0 lists
- 星星与延迟连线: 152 blocks, 2 costumes, 3 variables, 2 lists

## Extensions

pen

## Common Opcodes

- `operator_random`: 32
- `data_setvariableto`: 15
- `data_addtolist`: 14
- `control_wait`: 11
- `motion_gotoxy`: 10
- `looks_seteffectto`: 9
- `control_create_clone_of`: 8
- `control_create_clone_of_menu`: 8
- `looks_costume`: 8
- `looks_setsizeto`: 8
- `looks_switchcostumeto`: 8
- `data_itemoflist`: 4
- `control_repeat`: 2
- `data_deleteoflist`: 2
- `looks_changeeffectby`: 2
- `control_forever`: 1
- `control_start_as_clone`: 1
- `data_changevariableby`: 1

## Compatibility Notes

- This folder is an extracted copy of the compressed `.sb3`; keep the `.sb3` in `assets/examples/` as the runnable example.
- When reusing these patterns, preserve Scratch/Scraino shadow menu blocks for dropdown-like inputs.
- Prefer this as a reasoning example, not a fixed template.
