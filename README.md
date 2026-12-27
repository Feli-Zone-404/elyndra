# ELYNDRA — Greenoria Prototype (v0.1.0)

A small, playable, modular 2D platformer foundation built with Python + Pygame.
This is the first development slice of the larger seven-world design document.

## Run
1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Run `python -m pip install -r requirements.txt`.
4. Run `python main.py`.

## Controls
- A / D or Left / Right: move
- Space / W / Up: jump (hold briefly for variable jump height)
- J: attack
- Esc: pause / resume
- R: restart current level after defeat

## Included
- Three short Greenoria stages with progression
- Original procedural pixel-art style hero and creatures (no external assets required)
- Four enemy archetypes: crawler, hopper, flyer, spore turret
- Thorn King boss encounter at the end of stage 3
- Sky Jump double-jump ability unlocks after stage 1
- Collectible energy crystals, health, HUD, title/pause/game-over screens
- JSON save system and configurable difficulty
- Camera follow, parallax forest layers, particles, collision handling

## Project structure
- `core/`: game loop, scene flow, camera
- `player/`: hero movement, combat and drawing
- `enemies/`: enemy behavior and boss
- `worlds/greenoria/`: level definitions
- `graphics/`: procedural pixel-art and effects
- `ui/`: menus and HUD
- `save_system/`: persistent progress

## Notes
The art is drawn in code so the prototype runs without downloaded assets. The modules are
deliberately separated so later sprite sheets, audio, more worlds, abilities and levels can
replace or extend the prototype systems without rewriting the game loop.
