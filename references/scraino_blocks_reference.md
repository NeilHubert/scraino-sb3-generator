# Scraino Block Reference

This reference was mined from the local Scraino 0.2.21 app bundle and the bundled Akari example `.sb3` files under `C:\Program Files (x86)\Scraino\akari\examples`.

Use it as a capability map, not as a recipe list. A good project should choose blocks because the concept needs them: sensing for interaction, lists for memory, clones for many related actors, pen/stamp for generated marks, operators for geometry and dynamics, broadcasts/backdrops for scene state, and custom blocks for readable repeated logic.

The raw extracted inventory is stored beside this file:

- `references/scraino_block_inventory.json`

## How To Use This Reference

- Treat these categories and patterns as prompts for exploration, not as the set of approved answers.
- When a project idea feels flat, ask what hidden system could make it richer: growth, memory, pursuit, rhythm, chance under rules, collision, transformation, layers, phases, user control, or data-driven replay.
- Search beyond this document when useful: inspect bundled `.sb3` examples, extract block shapes from real Scratch projects, or look up Scratch/Scraino examples for the domain.
- New techniques are welcome if they can be expressed with reliable SB3 structures. Record reusable lessons back into the skill when they improve future generation.

## Extracted Scope

- Bundle opcodes after filtering UI noise: 288.
- Toolbox block types found in Scraino GUI XML fragments: 132.
- Bundled example opcodes with real input/field shapes: 68.
- Extensions seen in bundled examples: `pen`, `music`, `nano`.
- Other extension families present in the bundle: `videoSensing`, `arduino`, `dataArduino`.

## Core Categories

Motion:

- Common: `motion_movesteps`, `motion_turnright`, `motion_turnleft`, `motion_gotoxy`, `motion_goto`, `motion_glidesecstoxy`, `motion_glideto`, `motion_pointindirection`, `motion_pointtowards`, `motion_ifonedgebounce`, `motion_setx`, `motion_sety`, `motion_changexby`, `motion_changeyby`, `motion_setrotationstyle`, `motion_xposition`, `motion_yposition`, `motion_direction`.
- Creative uses: orbits, easing, steering, bouncing games, mouse-follow cursors, constellation pointers, falling/flowing particles, camera-like scrolling if the project genuinely needs it.

Looks:

- Common: `looks_show`, `looks_hide`, `looks_sayforsecs`, `looks_say`, `looks_thinkforsecs`, `looks_think`, `looks_switchcostumeto`, `looks_nextcostume`, `looks_switchbackdropto`, `looks_nextbackdrop`, `looks_changesizeby`, `looks_setsizeto`, `looks_changeeffectby`, `looks_seteffectto`, `looks_cleargraphiceffects`, `looks_gotofrontback`, `looks_goforwardbackwardlayers`, `looks_costumenumbername`, `looks_backdropnumbername`, `looks_size`.
- Extra/legacy-looking: `looks_changestretchby`, `looks_setstretchto`, `looks_hideallsprites`.
- Creative uses: flicker, depth/layers, flashing hit feedback, glowing stars, fade-in particles, costume-state machines, backdrop scene changes.

Sound and Music:

- Sound: `sound_play`, `sound_playuntildone`, `sound_stopallsounds`, `sound_changeeffectby`, `sound_seteffectto`, `sound_cleareffects`, `sound_changevolumeby`, `sound_setvolumeto`, `sound_volume`.
- Music extension: `music_playDrumForBeats`, `music_restForBeats`, `music_playNoteForBeats`, `music_setInstrument`, `music_setTempo`, `music_changeTempo`, `music_getTempo`.
- Creative uses: rhythm drawing, collision chimes, procedural melody, UI feedback, ambient loops. Avoid adding sound blocks unless the project concept benefits from sound.

Events and Control:

- Events: `event_whenflagclicked`, `event_whenkeypressed`, `event_whenthisspriteclicked`, `event_whenstageclicked`, `event_whenbackdropswitchesto`, `event_whenbroadcastreceived`, `event_broadcast`, `event_broadcastandwait`, `event_whengreaterthan`.
- Control: `control_wait`, `control_repeat`, `control_forever`, `control_if`, `control_if_else`, `control_wait_until`, `control_repeat_until`, `control_stop`, `control_create_clone_of`, `control_start_as_clone`, `control_delete_this_clone`.
- Extra/legacy-looking: `control_while`, `control_for_each`, `control_all_at_once`, `control_get_counter`, `control_incr_counter`, `control_clear_counter`.
- Creative uses: scene flow, staged animations, clone lifetimes, simple games, timed simulations, broadcast-driven multi-sprite choreography.

Sensing:

- Common: `sensing_touchingobject`, `sensing_touchingcolor`, `sensing_coloristouchingcolor`, `sensing_distanceto`, `sensing_askandwait`, `sensing_answer`, `sensing_keypressed`, `sensing_mousedown`, `sensing_mousex`, `sensing_mousey`, `sensing_loudness`, `sensing_timer`, `sensing_resettimer`, `sensing_of`, `sensing_current`, `sensing_dayssince2000`, `sensing_username`, `sensing_setdragmode`.
- Creative uses: mouse-target shooters, drag-to-draw tools, hover reveal, rhythm/loudness toys, timer-based motion, object-property queries. Use `mouse-pointer` collision when the object being "hit" is conceptually the cursor, not as a substitute for real game logic.

Operators:

- Arithmetic/comparison: `operator_add`, `operator_subtract`, `operator_multiply`, `operator_divide`, `operator_random`, `operator_lt`, `operator_equals`, `operator_gt`, `operator_and`, `operator_or`, `operator_not`, `operator_mod`, `operator_round`.
- Text/list helpers: `operator_join`, `operator_letter_of`, `operator_length`, `operator_contains`.
- Math function block: `operator_mathop` supports functions such as `abs`, `floor`, `ceiling`, `sqrt`, `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `ln`, `log`, `e ^`, `10 ^`.
- Extra/off-looking: `operator_map_off`, `operator_bitwise_not_off`, `operator_and_off`, `operator_or_off`, `operator_not_off`.
- Creative uses: sin/cos orbits, pendulum waves, easing, procedural landscapes, star brightness curves, score formulas, parametric drawing. Do not use trig just to show off; use it when the motion is naturally periodic or geometric.

Data, Lists, and Procedures:

- Variables: `data_setvariableto`, `data_changevariableby`, `data_showvariable`, `data_hidevariable`, `data_variable`.
- Lists: `data_addtolist`, `data_deleteoflist`, `data_insertatlist`, `data_replaceitemoflist`, `data_itemoflist`, `data_itemnumoflist`, `data_lengthoflist`, `data_listcontainsitem`, `data_showlist`, `data_hidelist`, `data_listcontents`.
- Procedures: `procedures_definition`, `procedures_prototype`, `procedures_call`, `argument_reporter_string_number`, `argument_reporter_boolean`.
- Creative uses: replaying mouse paths, flocking memory, trails, generated city floors/windows, dialogue state, recursion, reusable drawing blocks.

Pen:

- `pen_clear`, `pen_penDown`, `pen_penUp`, `pen_setPenColorToColor`, `pen_changePenHueBy`, `pen_setPenHueToNumber`, `pen_changePenShadeBy`, `pen_setPenShadeToNumber`, `pen_changePenSizeBy`, `pen_setPenSizeTo`, `pen_stamp`.
- Creative uses: fractals, recursive trees, trails, lightning, skyline/window logic, dynamic brushes, orbit paths, stamp-based texture. Prefer pen/procedures when the algorithm is the lesson; prefer sprites/assets when the visual object matters.

Video and Hardware Extensions:

- Video sensing: `videoSensing_whenMotionGreaterThan`, `videoSensing_videoOn`, `videoSensing_videoToggle`, `videoSensing_setVideoTransparency`.
- Nano: sensors and actuators such as `nano_lightSensor`, `nano_ultrasonicSensor`, `nano_setMotor`, `nano_setLED`, `nano_setServo`, `nano_rgb`, OLED drawing blocks, and several switch/sensor reporters.
- Arduino: pin read/write, analog PWM, servo/tone, LCD, RGB, ultrasonic, DHT/DS18B20/LM35/MPU6050, IR, serial, I2C, EEPROM.
- For normal visual `.sb3` generation, avoid hardware blocks unless the user explicitly wants a hardware project. If used, add the required extension id and inspect a bundled example shape first.

## Shadow Menu Inputs

These inputs look like dropdowns in the UI, but in exported Scratch/Scraino JSON they should usually point to a shadow menu block. Raw text literals can make Scraino report a project as damaged.

| Owner opcode | Input | Shadow menu opcode |
| --- | --- | --- |
| `control_create_clone_of` | `CLONE_OPTION` | `control_create_clone_of_menu` |
| `looks_switchcostumeto` | `COSTUME` | `looks_costume` |
| `looks_switchbackdropto` | `BACKDROP` | `looks_backdrops` |
| `looks_switchbackdroptoandwait` | `BACKDROP` | `looks_backdrops` |
| `motion_goto` | `TO` | `motion_goto_menu` |
| `motion_glideto` | `TO` | `motion_glideto_menu` |
| `motion_pointtowards` | `TOWARDS` | `motion_pointtowards_menu` |
| `sensing_keypressed` | `KEY_OPTION` | `sensing_keyoptions` |
| `sensing_touchingobject` | `TOUCHINGOBJECTMENU` | `sensing_touchingobjectmenu` |
| `sensing_distanceto` | `DISTANCETOMENU` | `sensing_distancetomenu` |
| `sensing_of` | `OBJECT` | `sensing_of_object_menu` |
| `event_broadcast` | `BROADCAST_INPUT` | `event_broadcast_menu` |
| `event_broadcastandwait` | `BROADCAST_INPUT` | `event_broadcast_menu` |
| `sound_play` | `SOUND_MENU` | `sound_sounds_menu` |
| `sound_playuntildone` | `SOUND_MENU` | `sound_sounds_menu` |
| `music_playDrumForBeats` | `DRUM` | `music_menu_DRUM` |
| `music_setInstrument` | `INSTRUMENT` | `music_menu_INSTRUMENT` |

Example shape:

```json
{
  "opcode": "looks_switchcostumeto",
  "inputs": {"COSTUME": [1, "menu_id"]},
  "fields": {}
}
```

```json
{
  "opcode": "looks_costume",
  "parent": "switch_block_id",
  "fields": {"COSTUME": ["costume name", null]},
  "shadow": true,
  "topLevel": false
}
```

## Technique Patterns

Curated example cases:

- `constellation_observatory_reveal`: small stars use broad clone scatter; bright stars generate runtime-random positions around a meaningful constellation skeleton and save those positions to lists; line drawing waits until after bright stars appear, then reads the same lists. This is the model for "randomness inside visual logic".
- `pollination_garden`: flower clones and bee clones do different jobs in one calm scene. This is the model for simple multi-actor composition that feels complete.
- `dynamic_mouse_brush`: mouse sensing records coordinates into lists, and small ball clones read those coordinates while applying per-clone color, brightness, and ghost effects. This is the model for user gesture memory plus particle rendering.
- `curated_interaction_examples`: two selected examples only. `02_password_door` shows ask/answer becoming a finished costume-state interaction. `08_color_sensor_maze` shows sensing blocks tied to visible scene logic. These are standards, not a bulk library.

Technique composition:

- A single `.sb3` may combine several techniques. Pick one primary mechanism that explains the project, then add only the supporting mechanisms that make it feel alive.
- Ask what the scene needs: interaction, memory, many actors, procedural marks, state changes, scoring, timing, sound, or visual assets. Match blocks to those needs instead of starting from a favorite block.
- Good combinations are often small but layered: mouse sensing + collision + score + hit effect; list memory + clones + ghost effect; sin/cos motion + pen trail + variable sliders; recursive pen drawing + clone leaves; city loops + random windows + lighting variables.
- Avoid both extremes: one-trick projects that only repeat a polygon/orbit, and overstuffed projects where every available category appears without purpose.

Mouse target game:

- Use `sensing_mousedown` plus `sensing_touchingobject` with the `mouse-pointer` menu when the cursor is the crosshair.
- Use variables for score and short `looks_changeeffectby` loops for hit feedback.
- Add decoys/enemies with separate sprites or costumes; do not reward arbitrary blank-space clicks.

Dynamic brush:

- Store `sensing_mousex` and `sensing_mousey` into two lists while the mouse is down.
- Clone small brush particles that move to list positions, with color/brightness/ghost effects.
- Limit or clear lists to keep the project responsive.

Orbit and wave motion:

- Use a variable angle, then set `x = centerX + radius * cos(angle)` and `y = centerY + radius * sin(angle)`.
- For nested orbits, make one sprite follow another sprite's current position rather than hardcoding everything to the stage center.
- Use pen trails only when the trail explains the motion.

Generative scenes:

- Use pen plus loops/procedures for structures such as city windows, trees, lightning, constellations, waves, mountains, and floor tiles.
- Use randomness for variation inside clear rules. Randomness should enrich the model, not replace the model.

Clone particles:

- The original sprite usually hides, sets costume/effects/position, creates a clone, then repeats.
- The clone starts with `control_start_as_clone`, shows, animates, and ends with `control_delete_this_clone`.
- Keep clone counts bounded; 100 to 200 is usually enough for classroom visuals.

Stateful scenes:

- Use broadcasts and backdrop changes when several sprites need to react to the same phase.
- Use lists/variables for persistent state, not only visual effects.

Dialogue and answer:

- Use `sensing_askandwait` when the user's text changes the project: choosing a mode, naming a sprite, entering a password, setting a number, or contributing a list item.
- Use `sensing_answer` immediately or store it in a variable/list. Pair it with `operator_equals`, `operator_join`, `operator_contains`, or length/letter operators when the answer controls behavior.
- Avoid fake interactivity: asking a question and then ignoring the answer teaches the wrong lesson.
- If the user specifically asks for a password door, quiz, story branch, form, or any other concrete dialogue project, finish that object faithfully before adding extra flourishes.

Input and sensing:

- Keyboard events are good for instruments, movement, mode switches, and step-by-step tools.
- Mouse coordinates and mouse down are good for drawing, aiming, dragging, attraction, and path recording.
- `touching color`, `touching object`, and `distance to` should represent real spatial logic in the scene.
- `timer`, `reset timer`, `current`, `loudness`, and `videoSensing` are excellent for broadening classroom projects beyond static visuals. Use them when the concept naturally involves reaction, time of day, sound, or camera motion.
- Do not add a sensing block merely because it is available. It should answer "what is the project sensing, and why does that matter?"

Lists as memory:

- Lists are not just scoreboards. Use them to remember user answers, generated star coordinates, mouse paths, clone IDs, dialogue history, or replay points.
- When clones need shared state, use lists carefully and keep clone counts bounded.

## Generation Checklist

Before shipping a generated `.sb3`:

- Confirm every asset referenced by `md5ext` exists in the zip.
- Confirm every `next`, `parent`, and input block reference resolves.
- Confirm menu-like inputs point to shadow menu blocks where required.
- Add extension ids such as `pen`, `music`, `videoSensing`, or `nano` only when their blocks are actually used.
- Keep logic inspectable: prefer loops, procedures, variables, lists, clones, and pen over giant baked SVG payloads.
