# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, FloatProperty

ADDON_ID = __package__


def get_prefs():
    return bpy.context.preferences.addons[ADDON_ID].preferences


def _on_toggle(self, _context):
    from . import keymaps, operators
    if self.enabled:
        keymaps.add()
    else:
        keymaps.remove()
        operators.cancel_running()


def _on_zoom_toggle(self, _context):
    from . import keymaps
    if self.enabled:
        keymaps.remove()
        keymaps.add()


class TOUCHPADNAV_AddonPreferences(bpy.types.AddonPreferences):
    bl_idname = ADDON_ID

    enabled: BoolProperty(
        name="Enable Touchpad Navigation",
        description="Shift+move pans, Cmd+move orbits, two-finger scroll zooms "
                    "in the 3D viewport",
        default=True, update=_on_toggle)

    use_zoom: BoolProperty(
        name="Two-Finger Scroll Zooms",
        description="Replace the default two-finger scroll (orbit) with zoom "
                    "in the 3D viewport",
        default=True, update=_on_zoom_toggle)

    pan_sensitivity: FloatProperty(
        name="Pan Sensitivity", description="1.0 keeps the scene under the pointer",
        default=1.0, min=0.05, soft_max=5.0, max=20.0)
    orbit_sensitivity: FloatProperty(
        name="Orbit Sensitivity", description="Degrees of rotation per pixel of pointer movement",
        default=0.4, min=0.01, soft_max=2.0, max=10.0)
    zoom_sensitivity: FloatProperty(
        name="Zoom Sensitivity", description="Zoom speed for two-finger scrolling",
        default=1.0, min=0.05, soft_max=5.0, max=20.0)

    invert_pan_x: BoolProperty(name="Invert Pan X", default=False)
    invert_pan_y: BoolProperty(name="Invert Pan Y", default=False)
    invert_orbit_x: BoolProperty(name="Invert Orbit X", default=False)
    invert_orbit_y: BoolProperty(name="Invert Orbit Y", default=False)
    invert_zoom: BoolProperty(
        name="Invert Zoom",
        description="Flip zoom direction. Default: two fingers up = zoom out, "
                    "down = zoom in (FreeCAD/SolidCraft style)",
        default=False)

    def draw(self, _context):
        col = self.layout.column()
        col.prop(self, "enabled")
        col.prop(self, "use_zoom")
        box = col.box()
        box.label(text="Sensitivity")
        box.prop(self, "pan_sensitivity")
        box.prop(self, "orbit_sensitivity")
        box.prop(self, "zoom_sensitivity")
        box = col.box()
        box.label(text="Direction")
        row = box.row()
        row.prop(self, "invert_pan_x")
        row.prop(self, "invert_pan_y")
        row = box.row()
        row.prop(self, "invert_orbit_x")
        row.prop(self, "invert_orbit_y")
        box.prop(self, "invert_zoom")
