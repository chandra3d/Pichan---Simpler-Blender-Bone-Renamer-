"""Pichan Bone Renamer addon."""

bl_info = {
    "name": "Pichan Bone Renamer",
    "description": "Quick bone renaming tool with Tab navigation",
    "author": "PiChand",
    "version": (1, 1, 0),
    "blender": (4, 5, 0),
    "location": "3D View > Sidebar > Bone Renamer",
    "category": "Animation",
}


def register():
    from .addon_register import register as _register

    _register()


def unregister():
    from .addon_register import unregister as _unregister

    _unregister()
