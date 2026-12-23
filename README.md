# Touchpad Navigation for Blender (macOS)

The "Touchpad" navigation style from FreeCAD and SolidCraft, for Blender's 3D
viewport on a Mac trackpad. No clicks needed:

| Gesture (pointer over the 3D viewport) | Action |
|---|---|
| Hold **Shift**, move the pointer with one finger | Pan |
| Hold **Command**, move the pointer with one finger | Orbit (turntable) |
| Two-finger scroll up / down | Zoom out / zoom in |

Releasing the key ends navigation immediately. Shift+Cmd orbits.

## Install

Download `touchpad_navigation-<version>.zip` from the Releases page, or build it:

1. `python3 tools/build_zip.py` (writes `dist/touchpad_navigation-<version>.zip`).
2. Blender > Edit > Preferences > Add-ons > Install... > pick the ZIP > tick
   **3D View: Touchpad Navigation**.

## Enable / disable

- **Touchpad** toggle at the right end of the 3D viewport header (the small arrow
  next to it opens sensitivity and invert settings), or
- Preferences > Add-ons > Touchpad Navigation > *Enable Touchpad Navigation*.

Turning it off removes all its keymap items at once.

## Settings (add-on preferences)

- Pan / orbit / zoom sensitivity.
- Invert pan X/Y, orbit X/Y, zoom.
- *Two-Finger Scroll Zooms*: turn off to keep Blender's default two-finger orbit.
- Zoom respects Blender's own *Zoom to Mouse Position* and orbit respects
  *Auto Perspective* (Preferences > Navigation).

Zoom default (checked on a real MacBook trackpad): two fingers up = zoom out, down =
zoom in, as in FreeCAD/SolidCraft. Blender 3.5 doesn't tell add-ons whether
macOS natural scrolling is on, so if your setting differs, tick *Invert Zoom*.

## How it works

- Pressing Shift or Command over the viewport's main region starts a modal
  operator (keymap items on `LEFT_SHIFT`/`RIGHT_SHIFT`/`OSKEY` *Press*). Pointer
  motion pans or orbits by editing the view directly, so no undo steps are pushed.
- Any other key or mouse-button press (Shift+D, Cmd+Z, Shift+click, ...) ends
  navigation and is passed on to Blender unchanged. So do Ctrl/Alt, losing
  window focus, and the pointer leaving the viewport region or moving over a
  sidebar, toolbar or header.
- Modifier state is re-read on every pointer move, so a lost key-release
  (e.g. after Cmd+Tab) cannot leave navigation stuck on.
- Plain two-finger scroll (`TRACKPADPAN`, no modifiers) is mapped to a zoom
  operator. Shift and Ctrl two-finger scrolling keep Blender's defaults.
- All keymap items live in the **add-on keyconfig**. The default and user
  keymaps are never edited, so disabling or uninstalling restores everything.

## Known limitations

- Shortcuts that start with Shift or Cmd: if the pointer moves between pressing
  Shift and pressing D, the view pans a little first.
- After navigation ends (pointer left the viewport, another key was pressed),
  press the modifier again to resume. Holding it while re-entering doesn't resume.
- Pointer travel is limited by the screen edge (no cursor wrapping).
- Orbit pivots around the view centre, not the selection.
- In camera view, Shift pans the camera frame; Cmd leaves camera view, as
  Blender's own orbit does.
