# SPDX-License-Identifier: GPL-3.0-or-later
import bpy

from .preferences import ADDON_ID


class VIEW3D_PT_touchpad_nav_settings(bpy.types.Panel):
    """Sensitivity and direction for touchpad navigation"""
    bl_label = "Touchpad Navigation"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'HEADER'
    bl_ui_units_x = 12

    def draw(self, context):
        addon = context.preferences.addons.get(ADDON_ID)
        if addon is None:
            return
        p = addon.preferences
        col = self.layout.column()
        col.prop(p, "enabled")
        col.prop(p, "use_zoom")
        col.separator()
        col.label(text="Sensitivity")
        col.prop(p, "pan_sensitivity", text="Pan")
        col.prop(p, "orbit_sensitivity", text="Orbit")
        col.prop(p, "zoom_sensitivity", text="Zoom")
        col.separator()
        col.label(text="Invert")
        row = col.row(align=True)
        row.prop(p, "invert_pan_x", text="Pan X", toggle=True)
        row.prop(p, "invert_pan_y", text="Pan Y", toggle=True)
        row = col.row(align=True)
        row.prop(p, "invert_orbit_x", text="Orbit X", toggle=True)
        row.prop(p, "invert_orbit_y", text="Orbit Y", toggle=True)
        col.prop(p, "invert_zoom", text="Zoom", toggle=True)
        col.separator()
        col.label(text="Saved with Blender preferences", icon='INFO')


def _draw_header_toggle(self, context):
    addon = context.preferences.addons.get(ADDON_ID)
    if addon is None:
        return
    row = self.layout.row(align=True)
    row.prop(addon.preferences, "enabled", text="Touchpad", icon='VIEW_PAN')
    row.popover(panel="VIEW3D_PT_touchpad_nav_settings", text="")


def register():
    bpy.utils.register_class(VIEW3D_PT_touchpad_nav_settings)
    bpy.types.VIEW3D_HT_header.append(_draw_header_toggle)


def unregister():
    bpy.types.VIEW3D_HT_header.remove(_draw_header_toggle)
    bpy.utils.unregister_class(VIEW3D_PT_touchpad_nav_settings)
