# Interaction Exploration Patterns

Use this note when a request asks for "random", "interesting", "open students' eyes", or otherwise invites exploration. The point is not to include every feature in every `.sb3`; the point is to choose features because they fit the experience.

If the user gives a concrete target, do not treat this note as permission to wander. Build the requested thing first, with the appropriate mechanisms.

## Exploration Mindset

The reference files are maps, not fences. Do not limit ideas to the listed technique patterns or recently mentioned tricks.

- For concrete requests, complete the requested artifact faithfully. Use imagination to solve the request well, not to drift away from it.
- For random, broad, exploratory, or open-ended prompts, deliberately explore a wide design space and avoid repeating one mechanism.
- Start from the intended experience, visual logic, or classroom concept, not from a favorite block.
- Generate several possible implementation angles before coding: interaction model, visual generation model, state/memory model, clone/actor model, and asset/backdrop model.
- Inspect local inventory, bundled examples, prior generated projects, or online Scratch examples only when stuck, when a block shape is unfamiliar, or when broader inspiration would help.
- Prefer the simplest implementation that makes the idea feel alive, but allow multiple mechanisms when they serve different roles.

## Design From Mechanisms

Start by picking a primary mechanism and one supporting mechanism:

- Conversation: ask the user something, use the answer to choose a branch, personalize output, or fill a list.
- Instrument: keyboard or click input creates visible notes, rhythm, or sound feedback.
- Game: mouse, keyboard, timer, score, collision, and short feedback loops.
- Memory: lists store a path, constellation points, user words, generated positions, or replay data.
- Sensor toy: current time, loudness, touching color, distance, username, or video motion changes the scene.
- Actor system: one hidden factory sprite creates bounded clones; each clone shows, animates, then deletes or settles.
- Drawing system: pen/stamp records an algorithm or user gesture.
- Scene state: costume/backdrop changes or broadcasts mark phases such as locked/open, day/night, waiting/playing.

## Dialogue Blocks

`sensing_askandwait` and `sensing_answer` should change the project. Good uses:

- Password door: answer controls an `if/else` costume state.
- Mood garden: answer sets a variable that changes clone colors and growth.
- Guestbook constellation: answers are added to a list, then visualized.
- Number prompt: answer becomes a loop count, speed, size, or difficulty.

Avoid asking a question and ignoring the answer.

## Less-Obvious Sensing

Useful sensing families:

- `timer` and `reset timer`: reaction games, speed challenges, timed reveals.
- `current`: day/night scenes, clock toys, date-sensitive greetings.
- `loudness`: clap fireworks, voice-controlled brightness, rhythm triggers.
- `touching color`: color mazes, paint analyzers, zone-based rules.
- `sensing_setdragmode`: draggable lab objects or tactile tools.
- `videoSensing_*`: camera-motion particles or motion-triggered scenes when the environment supports it.

## Open-Ended Pack Quality

When making a batch such as "10 random `.sb3` projects", variety is a requirement, not decoration. Do not generate a pack where most projects are only one pen sprite drawing a repeated polygon, spiral, or radial turn pattern.

For a 10-project pack, aim for at least six distinct primary mechanisms. A balanced pack might include:

1. ask/answer branch
2. ask/answer plus list memory
3. keyboard music
4. timer reaction game
5. mouse path replay
6. touch-color maze
7. current-time scene
8. loudness sensing
9. clone ecology or particle system
10. one pen/stamp algorithm

A project may still be compact. The important part is that each project teaches a different way to think in Scratch. Quality matters more than count: do not add mediocre examples to the skill just because they were generated.

Reject a batch plan and redesign it if:

- More than three projects share the same core mechanism or visual structure.
- Most projects have only one sprite, no interaction, no state, and no meaningful behavior beyond drawing a static shape.
- The titles differ but the block graphs are essentially `repeat -> move -> turn`.
- Randomness merely changes numeric parameters without changing the model of the project.

## Openable SB3 Reminders

- Dropdown inputs such as costume, clone target, touching object, sound, and key reporter menus often need shadow menu blocks.
- Add extension ids only when blocks from that extension are used: `pen`, `music`, `videoSensing`, etc.
- Keep generated assets simple and let blocks carry the logic.
- Validate `project.json`, asset files, block references, and SVG parsing after generation unless the user explicitly says to skip validation.

## Curated Examples

See `assets/examples/curated_interaction_examples/` for the two selected examples:

- `02_password_door.sb3`: answer-driven `if/else` costume state.
- `08_color_sensor_maze.sb3`: touching-color zones plus keyboard/drag input.

These examples should calibrate judgment:

- Specific request: finish the requested object faithfully, as in the password door.
- Open exploration: use an appropriate Scratch feature to create real behavior, as in the color-sensing scene.
