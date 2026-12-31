# isomono art demo

A small Godot 4.8 project for trying out a two-tone isometric line style: one room, one character, three lights. Open `project.godot` in Godot and press F5.

| Key | Does |
|---|---|
| WASD or arrows, Shift | Walk, run |
| E | Use the nearby lamp, stove or window |
| 1, 2, 3 | Moon, lamp, stove on or off |
| Tab | Next colors: Night, Black, Paper, Blueprint, Amber |
| P | Chunky pixels, or smooth lines with hatching |
| H | Hide the help text |

## Where the look comes from

The scene is ordinary 3D under a fixed camera, tilted 30 degrees so floor lines climb exactly 1 pixel for every 2 across.

- `assets/shaders/ink.gdshader` draws the whole picture in two colors: lines, dots, hatching and the moonbeam. Its settings are on the `Ink` node in `scenes/main.tscn`.
- `assets/shaders/surface.gdshader` hands it the light and shapes. Every model uses it.
- Colors are `PALETTES` at the top of `scripts/main.gd`. `PIXEL_HEIGHT` there sets how chunky the pixels are.
- Lights are the `Moon`, `Lamp` and `Stove` nodes in `scenes/main.tscn`.
- `poses_per_second` on the player steps the animation in the pixel version, which keeps its lines from flickering.

## Models

Made in Blender. Change `art/room.blend` or `art/character.blend`, save, then send it to the game:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b art/room.blend --python-exit-code 1 -P tools/blender/export_room.py
/Applications/Blender.app/Contents/MacOS/Blender -b art/character.blend --python-exit-code 1 -P tools/blender/export_character.py
```

The `build_*.py` scripts next to those make both files from nothing, and overwrite them.

Vertex colors are instructions, not colors. Red: 0 for bare lines, 0.5 for lines that never fade in the dark, 1 for solid fill. Green: a part number, with a line drawn where it changes. Blue: glow. Objects ending in `-colonly` are unseen collision.

## Character and motion

One skinned mesh on a 65-bone Skeleton3D, using the skeleton of the motion library, so all 43 of its clips play without retargeting. The demo uses Idle, Walk, Jog_Fwd and Interact.

Motion: [Universal Animation Library, Standard](https://quaternius.com/packs/universalanimationlibrary.html) by Quaternius, CC0. License in `assets/motion`.
