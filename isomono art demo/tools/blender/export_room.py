"""Sends a hand-edited art/room.blend to the game.

    Blender -b art/room.blend --python-exit-code 1 -P tools/blender/export_room.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import export
export(os.path.join(HERE, "..", "..", "assets", "models", "room.glb"), export_animations=False)
