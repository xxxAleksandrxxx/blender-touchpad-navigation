# SPDX-License-Identifier: GPL-3.0-or-later
import math

import bpy
from bpy_extras import view3d_utils
from mathutils import Quaternion, Vector

from .preferences import get_prefs

# Bumped to make every running modal instance exit on its next event
# (add-on disabled, toggled off, or unregistered).
_generation = 0

MOVE_EVENTS = {'MOUSEMOVE', 'INBETWEEN_MOUSEMOVE'}
NAV_MODIFIERS = {'LEFT_SHIFT', 'RIGHT_SHIFT', 'OSKEY'}
OTHER_MODIFIERS = {'LEFT_CTRL', 'RIGHT_CTRL', 'LEFT_ALT', 'RIGHT_ALT'}
# Events that must not end navigation; passed on to Blender unchanged.
KEEP_EVENTS = {
    'NONE', 'TRACKPADPAN', 'TRACKPADZOOM', 'MOUSEROTATE', 'MOUSESMARTZOOM',
    'WHEELUPMOUSE', 'WHEELDOWNMOUSE', 'WHEELINMOUSE', 'WHEELOUTMOUSE',
    'NDOF_MOTION', 'WINDOW_ACTIVATE',
}
# Regions that can overlap the viewport's main region (Region Overlap).
OVERLAP_REGIONS = {'UI', 'TOOLS', 'HEADER', 'TOOL_HEADER', 'HUD', 'NAVIGATION_BAR', 'FOOTER'}


def cancel_running():
    global _generation
    _generation += 1


def _pointer_in_main_region(area, region, x, y):
    """x, y in window coordinates. True when inside `region` and not over a
    visible sidebar/toolbar/header drawn on top of it."""
    if not (region.x <= x < region.x + region.width and
            region.y <= y < region.y + region.height):
        return False
    for r in area.regions:
        if r.type in OVERLAP_REGIONS and r.width > 1 and r.height > 1:
            if r.x <= x < r.x + r.width and r.y <= y < r.y + r.height:
                return False
    return True


def _view3d_poll(context):
    return (context.area is not None and context.area.type == 'VIEW_3D'
            and context.region is not None and context.region.type == 'WINDOW'
            and context.region_data is not None)


# --------------------------------------------------------------------------
# View math (operates directly on RegionView3D; no undo steps are pushed)

def pan(region, rv3d, x0, y0, dx, dy, prefs):
    """x0, y0: previous pointer position in region coordinates."""
    s = prefs.pan_sensitivity
    dx *= -s if prefs.invert_pan_x else s
    dy *= -s if prefs.invert_pan_y else s
    if rv3d.view_perspective == 'CAMERA':
        # Same scaling as Blender's camera-view pan (BKE_screen_view3d_zoom_to_fac).
        fac = ((math.sqrt(2.0) + rv3d.view_camera_zoom / 50.0) ** 2) / 4.0
        off = rv3d.view_camera_offset
        rv3d.view_camera_offset = (off[0] - dx / (region.width * fac * 2.0),
                                   off[1] - dy / (region.height * fac * 2.0))
        return
    depth = rv3d.view_location
    a = view3d_utils.region_2d_to_location_3d(region, rv3d, (x0, y0), depth)
    b = view3d_utils.region_2d_to_location_3d(region, rv3d, (x0 + dx, y0 + dy), depth)
    if a is not None and b is not None:
        rv3d.view_location = depth + (a - b)  # scene follows the pointer


def orbit(rv3d, dx, dy, prefs):
    """Turntable orbit around view_location: world Z for horizontal movement,
    the view's own X axis for vertical movement."""
    if rv3d.lock_rotation:
        return
    k = math.radians(prefs.orbit_sensitivity)
    if prefs.invert_orbit_x:
        dx = -dx
    if prefs.invert_orbit_y:
        dy = -dy
    if rv3d.view_perspective == 'CAMERA':
        rv3d.view_perspective = 'PERSP'
    if rv3d.is_orthographic_side_view:
        # Leaving Top/Front/... : mark as a user view, as Blender's orbit does.
        rv3d.is_orthographic_side_view = False
        if (bpy.context.preferences.inputs.use_auto_perspective
                and rv3d.view_perspective == 'ORTHO'):
            rv3d.view_perspective = 'PERSP'
    q = rv3d.view_rotation.copy()  # view -> world
    q = Quaternion((0.0, 0.0, 1.0), -dx * k) @ q
    q = q @ Quaternion((1.0, 0.0, 0.0), dy * k)
    q.normalize()
    rv3d.view_rotation = q


def zoom(region, rv3d, mx, my, amount, prefs):
    """amount > 0 zooms in. mx, my: pointer in region coordinates."""
    if rv3d.view_perspective == 'CAMERA':
        rv3d.view_camera_zoom = max(-30.0, min(600.0, rv3d.view_camera_zoom + amount * 0.5))
        return
    f = math.exp(-amount * 0.01)
    new_dist = max(1e-4, rv3d.view_distance * f)
    f = new_dist / rv3d.view_distance
    if bpy.context.preferences.inputs.use_zoom_to_mouse:
        p = view3d_utils.region_2d_to_location_3d(region, rv3d, (mx, my), rv3d.view_location)
        if p is not None:
            rv3d.view_location = p + (rv3d.view_location - p) * f
    rv3d.view_distance = new_dist


# --------------------------------------------------------------------------

class TOUCHPADNAV_OT_modifier_navigate(bpy.types.Operator):
    """Pan (Shift) or orbit (Cmd) the 3D view by moving the pointer while the
    key is held. Ends when the key is released or anything else happens"""
    bl_idname = "view3d.touchpad_nav_modifier"
    bl_label = "Touchpad Modifier Navigation"
    bl_options = {'INTERNAL'}  # no undo, not shown in search or redo panel

    @classmethod
    def poll(cls, context):
        return _view3d_poll(context)

    def invoke(self, context, event):
        if not get_prefs().enabled:
            return {'CANCELLED', 'PASS_THROUGH'}
        self.area, self.region, self.rv3d = context.area, context.region, context.region_data
        if not _pointer_in_main_region(self.area, self.region, event.mouse_x, event.mouse_y):
            return {'CANCELLED', 'PASS_THROUGH'}
        self.last = (event.mouse_x, event.mouse_y)
        self.gen = _generation
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL', 'PASS_THROUGH'}

    def _end(self, result='FINISHED'):
        return {result, 'PASS_THROUGH'}

    def modal(self, context, event):
        if self.gen != _generation:
            return {'CANCELLED', 'PASS_THROUGH'}
        t = event.type
        try:
            if t in MOVE_EVENTS:
                return self._on_move(event)
        except ReferenceError:  # area/region closed while navigating
            return self._end('CANCELLED')

        if t in NAV_MODIFIERS:
            if event.value == 'RELEASE':
                other_held = event.shift if t == 'OSKEY' else event.oskey
                if not other_held:
                    return self._end()
                return {'PASS_THROUGH'}  # one of two modifiers released: keep going
            # Second modifier pressed (Shift then Cmd): switch mode in this
            # instance. Consumed so the keymap doesn't start a second modal;
            # Blender tracks modifier state independently of consumption.
            return {'RUNNING_MODAL'}
        if t in OTHER_MODIFIERS or t == 'WINDOW_DEACTIVATE':
            return self._end()
        if t in KEEP_EVENTS or t.startswith('TIMER') or event.value == 'RELEASE':
            return {'PASS_THROUGH'}
        # Any key or button press (Shift+D, Cmd+Z, Shift+click, ...): stop
        # navigating and let Blender handle the event normally.
        return self._end()

    def _on_move(self, event):
        # Modifier state is re-read on every move, so a lost key-release
        # (e.g. Cmd+Tab away) cannot leave navigation stuck on.
        if event.ctrl or event.alt or not (event.shift or event.oskey):
            return self._end()
        x, y = event.mouse_x, event.mouse_y
        if not _pointer_in_main_region(self.area, self.region, x, y):
            return self._end()
        dx, dy = x - self.last[0], y - self.last[1]
        x0, y0 = self.last[0] - self.region.x, self.last[1] - self.region.y
        self.last = (x, y)
        if dx or dy:
            prefs = get_prefs()
            if event.oskey:
                orbit(self.rv3d, dx, dy, prefs)
            else:
                pan(self.region, self.rv3d, x0, y0, dx, dy, prefs)
            self.region.tag_redraw()
        return {'RUNNING_MODAL'}


class TOUCHPADNAV_OT_trackpad_zoom(bpy.types.Operator):
    """Zoom the 3D view with two-finger vertical scrolling"""
    bl_idname = "view3d.touchpad_nav_zoom"
    bl_label = "Touchpad Zoom"
    bl_options = {'INTERNAL'}

    @classmethod
    def poll(cls, context):
        return _view3d_poll(context)

    def invoke(self, context, event):
        prefs = get_prefs()
        if not (prefs.enabled and prefs.use_zoom) or event.type != 'TRACKPADPAN':
            return {'PASS_THROUGH'}
        region = context.region
        if not _pointer_in_main_region(context.area, region, event.mouse_x, event.mouse_y):
            return {'PASS_THROUGH'}
        # For TRACKPADPAN, Blender 3.5 keeps the real pointer in mouse_x/y and
        # sets mouse_prev = pointer - scroll delta (wm_event_system.cc 5277-5294).
        # Default matches FreeCAD/SolidCraft as tested on the user's Mac:
        # two fingers up = zoom out, down = zoom in. Sign flipped after the
        # first real-trackpad test (the unflipped delta zoomed the other way).
        amount = (event.mouse_prev_y - event.mouse_y) * prefs.zoom_sensitivity
        if prefs.invert_zoom:
            amount = -amount
        if amount:
            zoom(region, context.region_data,
                 event.mouse_x - region.x, event.mouse_y - region.y, amount, prefs)
            region.tag_redraw()
        return {'FINISHED'}


class TOUCHPADNAV_OT_toggle(bpy.types.Operator):
    """Turn touchpad navigation on or off"""
    bl_idname = "view3d.touchpad_nav_toggle"
    bl_label = "Toggle Touchpad Navigation"

    def execute(self, context):
        p = get_prefs()
        p.enabled = not p.enabled
        self.report({'INFO'}, "Touchpad navigation " + ("on" if p.enabled else "off"))
        return {'FINISHED'}
