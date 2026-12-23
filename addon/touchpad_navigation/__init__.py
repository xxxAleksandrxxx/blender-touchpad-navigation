# SPDX-License-Identifier: GPL-3.0-or-later
"""Touchpad navigation for the 3D viewport, FreeCAD/SolidCraft "Touchpad" style (macOS).

Hold Shift + move pointer  -> pan
Hold Command + move pointer -> orbit
Two-finger scroll up/down  -> zoom

The add-on only adds items to the *add-on* keyconfig (wm.keyconfigs.addon);
it never edits the default or user keymaps, so disabling or uninstalling it
leaves the user's keymap exactly as it was.
"""

bl_info = {
    "name": "Touchpad Navigation",
    "author": "Aleksandr D",
    "version": (0, 3, 0),
    "blender": (3, 5, 0),
    "location": "3D Viewport > Header (Touchpad toggle); Preferences > Add-ons",
    "description": "Shift+move to pan, Cmd+move to orbit, two-finger scroll to zoom, no clicks",
    "category": "3D View",
}

if "bpy" in locals():  # support "Reload Scripts"
    import importlib
    from . import preferences, operators, keymaps, ui
    for _m in (preferences, operators, keymaps, ui):
        importlib.reload(_m)
else:
    from . import preferences, operators, keymaps, ui

import bpy  # noqa: E402

_classes = (
    preferences.TOUCHPADNAV_AddonPreferences,
    operators.TOUCHPADNAV_OT_modifier_navigate,
    operators.TOUCHPADNAV_OT_trackpad_zoom,
    operators.TOUCHPADNAV_OT_toggle,
)


def register():
    for cls in _classes:
        bpy.utils.register_class(cls)
    ui.register()
    if preferences.get_prefs().enabled:
        keymaps.add()


def unregister():
    keymaps.remove()
    operators.cancel_running()
    ui.unregister()
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
