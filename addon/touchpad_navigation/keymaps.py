# SPDX-License-Identifier: GPL-3.0-or-later
"""Keymap items, all in the add-on keyconfig. Nothing in the default or user
keyconfig is modified, so removal is a complete restore."""
import bpy

_items = []  # (keymap, keymap_item)


def add():
    if _items:
        return
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:  # background mode
        return
    from .preferences import get_prefs
    km = kc.keymaps.new(name="3D View", space_type='VIEW_3D', region_type='WINDOW')

    # any=True: also start when another modifier is already down
    # (e.g. Shift held, then Cmd pressed). Cocoa reports both Shift keys as
    # LEFT_SHIFT; RIGHT_SHIFT is bound too for other platforms.
    for key in ('LEFT_SHIFT', 'RIGHT_SHIFT', 'OSKEY'):
        kmi = km.keymap_items.new("view3d.touchpad_nav_modifier", key, 'PRESS', any=True)
        _items.append((km, kmi))

    if get_prefs().use_zoom:
        # No modifiers: Shift/Ctrl + two-finger scroll keep Blender's defaults.
        kmi = km.keymap_items.new("view3d.touchpad_nav_zoom", 'TRACKPADPAN', 'ANY')
        _items.append((km, kmi))


def remove():
    for km, kmi in _items:
        try:
            km.keymap_items.remove(kmi)
        except (ReferenceError, RuntimeError):
            pass
    _items.clear()
