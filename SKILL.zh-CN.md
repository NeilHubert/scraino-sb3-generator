---
name: scraino-sb3-generator
description: 将自然语言描述的 Scraino/Scratch 项目需求转换成真正的 `.sb3` 文件，只使用 Python 标准库。适用于需要设计基础 Scratch/Scraino 项目、生成新的 `.sb3`、打包 `project.json` 和资源、创建角色/脚本/自制积木、或验证 SB3 zip 的任务。若只是要文本积木或 HTML/PNG 预览，请优先使用 Scraino 课程类 skill。
---

# Scraino SB3 生成器

本 skill 用于生成 Scraino 或 Scratch 能打开的真实 `.sb3` 文件。Scraino 安装在 `C:\Program Files (x86)\Scraino`，但生成 `.sb3` 不需要启动 Scraino。

目标是把自然语言课堂/项目需求转换成新的 `.sb3`，不是只运行几个固定 demo。

## 默认流程

遇到新的自然语言需求，先读：

`references/natural_language_to_sb3_workflow.md`

然后：

1. 把需求整理成项目规格：舞台、角色、脚本、变量/列表、自制积木、预期行为。
2. 如果需求适合 plan 模型，就在用户工作区写一个 JSON plan，然后运行 `scripts/create_from_plan_sb3.py`。
3. 如果需要 plan 不支持的积木，就参考内置脚本，在用户工作区新建或修改生成脚本。
4. 生成 `.sb3` 到用户工作区。
5. 验证 zip、`project.json`、资源文件和 block 引用；如果用户明确说不用检查，则可跳过验证。
6. 验证阶段运行 `scripts/scraino_gui_probe.py` 做 Scraino VM 导入检查，用短输出判断是否真的能被 Scraino 接受。

除非用户明确要某个 demo，否则不要只运行固定 demo。

## 兼容性经验

优先生成紧凑的 Scratch 原生项目，不要轻易把效果预渲染成大量资源。Scraino 更适合打开“少量 SVG 资源 + 正常角色 + 真实积木”的项目；几百个服装帧或几千个展开积木节点容易增加打开风险。

使用 Scraino toolbox 中真实存在的积木；不确定时先查 `references/scraino_block_inventory.json` 和 `references/scraino_blocks_reference.md`。

遇到经典项目或经典算法，先搜索已有 Scratch/Scraino 实现，再改造成当前需求。

制作画笔艺术、分形、海龟绘图和课堂演示时：

- 尽量只用一个简单背景 SVG 和一个简单角色服装。
- 用 `pen` 扩展和 Scratch 积木在运行时画出结果。
- 保持积木图小而可读；优先使用循环、自制积木和参数，不要把绘图步骤无脑展开。
- 除非用户明确要帧动画，否则避免用大量 SVG 服装帧模拟动画。
- 带参数自制积木可参考 `references/recursive_fractal_tree_case.md`：`procedures_prototype` 持有参数 reporter 阴影，`procedures_call` 的 mutation 使用同一组 argument IDs。

## 起点材料

按 plan 生成：

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\scraino-sb3-generator"
python "$skillDir\scripts\create_from_plan_sb3.py" --plan ".\plan.json" --output ".\project.sb3"
```

小 demo 生成器：

```powershell
python "$skillDir\scripts\create_basic_sb3.py" --output ".\hello.sb3" --mode hello --say "你好，Scraino！"
python "$skillDir\scripts\create_basic_sb3.py" --output ".\custom_block_demo.sb3" --mode custom --say "我会使用自制积木"
```

`references/example_plan.json` 是一个简短 plan 示例。

可复制的 `.sb3` 示例在 `assets/examples/`。AI 阅读时看展开版：

- `references/extracted_sb3/plan_counter_move/SUMMARY.md`，再看 `project.json`
- `references/extracted_sb3/custom_block_demo/SUMMARY.md`，再看 `project.json`
- `references/recursive_fractal_tree_case.md`：紧凑递归画笔/自制积木参数案例

紧凑分形树示例文件是 `assets/examples/recursive_fractal_tree_minimal.sb3`。

## Plan 支持的命令

`create_from_plan_sb3.py` 支持：

- `say`、`think`
- `move`、`turn_right`、`turn_left`、`go_to_xy`
- `wait`
- `repeat`、`forever`
- `set_variable`、`change_variable`
- 无参数 `call_custom` 和无参数自制积木定义

如果项目需要广播、侦测、克隆、声音、画笔、列表或更复杂的运算表达式，就修改脚本扩展 opcode。

## SB3 规则

`.sb3` 是 zip，里面必须有 `project.json`，以及所有服装/背景资源，资源文件名使用 `md5ext`。

Scratch 3 项目结构：

- 舞台 target 在前
- 角色 target 在后
- 根字段包括 `targets`、`monitors`、`extensions`、`meta`
- 顶层事件积木要有 `topLevel: true`、`x`、`y`
- 所有 `next`、`parent` 和输入 block id 都必须能找到
- 为兼容 Scraino，清空列表必须使用 `data_deleteoflist`，并设置 `INDEX: [1, [10, "all"]]`，也就是“删除列表的第 all 项”。不要使用新版 `data_deletealloflist`，否则 Scraino 可能丢失包含它的脚本或自定义积木定义。

手写或调试 block JSON 时读 `references/sb3-format-notes.md`。
检查示例项目时读 `references/extracted_sb3/README.md`。

## 与 Scratchblocks 类 Skill 的区别

需要真实 `.sb3` 文件时用本 skill。

如果用户要文本积木、可编辑 HTML 预览或 PNG 图片导出，用 `scraino-generator` 或 `scraino-lesson-generator`。

## 验证

生成后：

1. 当作 zip 打开 `.sb3`。
2. 用 UTF-8 解析 `project.json`。
3. 确认服装/背景引用的所有 `md5ext` 资源都在 zip 中。
4. 确认所有 block 引用都能解析。
5. 运行 skill 内置的 Scraino GUI/VM 导入探针：

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\scraino-sb3-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\scraino_gui_probe.py" ".\project.sb3" --no-screenshot --fail-on-error
```

`IMPORT OK` 表示 Scraino 捆绑的 VM 接受该项目；`IMPORT FAIL` 会尽量给出 schema 路径和错误，例如某个 block input `should be array`。优先看 `scraino_probe_summary.json`，只有摘要不够时再读完整 `scraino_probe_report.json`。

该探针使用 `assets/scraino_gui/` 里的已解包 Scraino GUI，所以正常验证不依赖当前工作区，也不需要重新读取 Scraino 的 `app.asar`。它的 HTTP server 会动态返回 `index.html`、清理后的 `gui.js` 和 GUI 资源；验证输出目录应只包含 `scraino_probe_summary.json`、`scraino_probe_report.json` 和可选截图。它仍会用 Playwright 调本机 Chrome；如果 Python 环境缺依赖，把 `playwright==1.42.0` 和 `greenlet==3.0.3` 装到常用 Codex Python 环境。

这只是验证阶段工具。除非短摘要不足以修 `.sb3`，不要检查内置 GUI JavaScript 或完整 probe report，避免干扰生成项目本身。

6. 输出必须在用户工作区，不要写进 skill 文件夹。

## 最终回复

用用户语言回复。给出 `.sb3` 路径、行为摘要、使用或修改的 plan/脚本，并说明结构验证是否通过。
