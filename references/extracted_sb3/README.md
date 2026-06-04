# Extracted SB3 References

These folders unpack recommended `.sb3` examples so agents can inspect `project.json` without opening binary zip files.

Read order:

1. `plan_counter_move/SUMMARY.md`
2. `plan_counter_move/project.json`
3. `custom_block_demo/SUMMARY.md`
4. `custom_block_demo/project.json`
5. `constellation_observatory_reveal/SUMMARY.md`
6. `pollination_garden/SUMMARY.md`
7. `dynamic_mouse_brush/SUMMARY.md`

The `.sb3` files in `assets/examples/` are copyable packages. These extracted folders are read-oriented references.

Regenerate an extracted folder with:

```powershell
python "$skillDir\scripts\extract_sb3_project.py" "$skillDir\assets\examples\plan_counter_move.sb3" "$skillDir\references\extracted_sb3\plan_counter_move"
```
