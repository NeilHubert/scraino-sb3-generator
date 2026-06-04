# Block Shapes Cheatsheet

Use this file before searching large generated examples. It records common Scratch 3 JSON shapes that Scraino import is picky about.

## Input Literals

Wrap literal inputs as Scratch arrays:

```json
"STEPS": [1, [4, "10"]]
"MESSAGE": [1, [10, "hello"]]
"COLOR": [1, [9, "#ffcc00"]]
```

For reporter blocks used as inputs:

```json
"VALUE": [3, "reporter_block_id", [4, ""]]
"CONDITION": [2, "boolean_block_id"]
```

## Variables

Variable storage lives on the owning target:

```json
"variables": {
  "var_score": ["score", 0]
}
```

Set/change fields reference the same id:

```json
"fields": {"VARIABLE": ["score", "var_score"]}
```

Variable reporter input:

```json
{
  "opcode": "data_variable",
  "fields": {"VARIABLE": ["score", "var_score"]}
}
```

## Shadow Menus

Dropdown-like inputs should point to menu shadow blocks, not raw text literals.

Keyboard sensing:

```json
{
  "opcode": "sensing_keypressed",
  "inputs": {"KEY_OPTION": [1, "key_menu_id"]}
}
```

```json
{
  "opcode": "sensing_keyoptions",
  "parent": "keypressed_id",
  "shadow": true,
  "fields": {"KEY_OPTION": ["up arrow", null]}
}
```

Touching object:

```json
{
  "opcode": "sensing_touchingobject",
  "inputs": {"TOUCHINGOBJECTMENU": [1, "touch_menu_id"]}
}
```

```json
{
  "opcode": "sensing_touchingobjectmenu",
  "parent": "touching_id",
  "shadow": true,
  "fields": {"TOUCHINGOBJECTMENU": ["SpriteName", null]}
}
```

Create clone of myself:

```json
{
  "opcode": "control_create_clone_of",
  "inputs": {"CLONE_OPTION": [1, "clone_menu_id"]}
}
```

```json
{
  "opcode": "control_create_clone_of_menu",
  "parent": "create_clone_id",
  "shadow": true,
  "fields": {"CLONE_OPTION": ["_myself_", null]}
}
```

Switch costume:

```json
{
  "opcode": "looks_switchcostumeto",
  "inputs": {"COSTUME": [1, "costume_menu_id"]}
}
```

```json
{
  "opcode": "looks_costume",
  "parent": "switch_costume_id",
  "shadow": true,
  "fields": {"COSTUME": ["costume name", null]}
}
```

## Clone Scripts

Clone hats are top-level blocks:

```json
{
  "opcode": "control_start_as_clone",
  "topLevel": true,
  "x": 80,
  "y": 80
}
```

Delete clone:

```json
{"opcode": "control_delete_this_clone"}
```

## Search Patterns

When this file is not enough, search narrowly:

```powershell
rg -n "def key_pressed|sensing_keypressed|sensing_keyoptions" .
rg -n "def create_clone|control_create_clone_of_menu" .
rg -n "sensing_touchingobjectmenu|looks_costume|event_broadcast_menu" .
```
