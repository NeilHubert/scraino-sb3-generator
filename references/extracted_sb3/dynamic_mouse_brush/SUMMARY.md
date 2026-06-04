# 动态鼠标画笔

Source `.sb3`: `assets/examples/dynamic_mouse_brush.sb3`

## Behavior

按住鼠标拖动画出彩色柔光颗粒轨迹；程序把鼠标坐标加入 x/y 列表，再让小球克隆读取对应坐标并叠加随机色相、亮度、虚像淡出。

## Techniques

mouse sensing, lists as path memory, clones, random color effects, starry backdrop

## Targets

- Stage: 0 blocks, 1 costumes, 0 variables, 0 lists
- 动态画笔小球: 37 blocks, 1 costumes, 1 variables, 2 lists

## Extensions

none

## Common Opcodes

- `operator_random`: 4
- `looks_seteffectto`: 3
- `control_wait`: 2
- `data_addtolist`: 2
- `data_deleteoflist`: 2
- `data_itemoflist`: 2
- `motion_gotoxy`: 2
- `sensing_mousex`: 2
- `sensing_mousey`: 2
- `control_create_clone_of`: 1
- `control_create_clone_of_menu`: 1
- `control_delete_this_clone`: 1
- `control_forever`: 1
- `control_if`: 1
- `control_repeat`: 1
- `control_start_as_clone`: 1
- `data_lengthoflist`: 1
- `data_setvariableto`: 1

## Compatibility Notes

- This folder is an extracted copy of the compressed `.sb3`; keep the `.sb3` in `assets/examples/` as the runnable example.
- When reusing these patterns, preserve Scratch/Scraino shadow menu blocks for dropdown-like inputs.
- Prefer this as a reasoning example, not a fixed template.
