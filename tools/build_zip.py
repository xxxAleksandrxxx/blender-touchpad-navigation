#!/usr/bin/env python3
"""Build a legacy Blender add-on ZIP without importing bpy or including caches."""
import ast
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'addon' / 'touchpad_navigation'


def build():
    tree = ast.parse((SOURCE / '__init__.py').read_text())
    info = next(ast.literal_eval(n.value) for n in tree.body
                if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'bl_info' for t in n.targets))
    version = '.'.join(map(str, info['version']))
    output = ROOT / 'dist' / f'touchpad_navigation-{version}.zip'
    output.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(SOURCE.rglob('*.py')):
            if '__pycache__' not in path.parts:
                archive.write(path, path.relative_to(SOURCE.parent))
    return output


if __name__ == '__main__':
    print(build())
