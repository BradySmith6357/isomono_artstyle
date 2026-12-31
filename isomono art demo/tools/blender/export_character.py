"""Sends a hand-edited art/character.blend to the game.

    Blender -b art/character.blend --python-exit-code 1 -P tools/blender/export_character.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import export
export(os.path.join(HERE, "..", "..", "assets", "models", "character.glb"), export_animations=False)
