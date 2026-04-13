"""Registration hub for Pichan Bone Renamer."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, CollectionProperty, IntProperty, StringProperty
from bpy.types import Operator, Panel, AddonPreferences, PropertyGroup, UIList


class PBR_BoneItem(PropertyGroup):
    bone_name: StringProperty(name="Bone Name")
    new_name: StringProperty(name="New Name")
    is_renamed: BoolProperty(name="Renamed", default=False)


class PBR_UL_BoneList(UIList):
    def draw_item(
        self, context, layout, data, item, icon, active_data, active_propname
    ):
        row = layout.row(align=True)
        row.prop(item, "bone_name", text="", emboss=False, icon="BONE_DATA")
        row.prop(item, "new_name", text="")
        row.prop(item, "is_renamed", text="", icon="CHECKMARK")


class PBR_OT_LoadBones(Operator):
    bl_idname = "pbr.load_bones"
    bl_label = "Load Bones"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        pbr = context.scene.pbr_state
        armature = context.active_object

        if not armature or armature.type != "ARMATURE":
            self.report({"WARNING"}, "No armature selected")
            return {"CANCELLED"}

        pbr.bones.clear()
        bones = list(armature.data.bones)
        for bone in bones:
            item = pbr.bones.add()
            item.bone_name = bone.name
            item.new_name = bone.name
            item.is_renamed = False

        self.report({"INFO"}, f"Loaded {len(bones)} bones")
        return {"FINISHED"}


class PBR_OT_RenameSelected(Operator):
    bl_idname = "pbr.rename_selected"
    bl_label = "Rename Selected"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        pbr = context.scene.pbr_state
        armature = context.active_object

        if not armature or armature.type != "ARMATURE":
            self.report({"WARNING"}, "No armature selected")
            return {"CANCELLED"}

        if pbr.bones_index < 0 or pbr.bones_index >= len(pbr.bones):
            self.report({"WARNING"}, "No bone selected in list")
            return {"CANCELLED"}

        item = pbr.bones[pbr.bones_index]
        if item.bone_name == item.new_name:
            self.report({"WARNING"}, "Name unchanged")
            return {"CANCELLED"}

        try:
            bone = armature.data.bones.get(item.bone_name)
            if bone:
                bone.name = item.new_name
                item.bone_name = item.new_name
                item.is_renamed = True
                self.report({"INFO"}, f"Renamed to {item.new_name}")
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}

        return {"FINISHED"}


class PBR_OT_RenameAll(Operator):
    bl_idname = "pbr.rename_all"
    bl_label = "Rename All"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        pbr = context.scene.pbr_state
        armature = context.active_object

        if not armature or armature.type != "ARMATURE":
            self.report({"WARNING"}, "No armature selected")
            return {"CANCELLED"}

        renamed_count = 0
        for item in pbr.bones:
            if item.bone_name != item.new_name:
                try:
                    bone = armature.data.bones.get(item.bone_name)
                    if bone:
                        bone.name = item.new_name
                        item.bone_name = item.new_name
                        item.is_renamed = True
                        renamed_count += 1
                except Exception:
                    pass

        self.report({"INFO"}, f"Renamed {renamed_count} bones")
        return {"FINISHED"}


class PBR_OT_NextBone(Operator):
    bl_idname = "pbr.next_bone"
    bl_label = "Next Bone"

    def execute(self, context):
        pbr = context.scene.pbr_state
        if not pbr.bones:
            return {"CANCELLED"}

        pbr.bones_index = (pbr.bones_index + 1) % len(pbr.bones)
        return {"FINISHED"}


class PBR_OT_PrevBone(Operator):
    bl_idname = "pbr.prev_bone"
    bl_label = "Prev Bone"

    def execute(self, context):
        pbr = context.scene.pbr_state
        if not pbr.bones:
            return {"CANCELLED"}

        pbr.bones_index = (pbr.bones_index - 1) % len(pbr.bones)
        return {"FINISHED"}


class PBR_PT_MainPanel(Panel):
    bl_label = "Bone Renamer"
    bl_idname = "PBR_PT_MainPanel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Bone Renamer"

    def draw(self, context):
        layout = self.layout
        pbr = context.scene.pbr_state
        armature = context.active_object

        if not armature or armature.type != "ARMATURE":
            layout.label(text="Select an armature", icon="INFO")
            layout.operator("pbr.load_bones", text="Load Bones", icon="IMPORT")
            return

        layout.template_list(
            "PBR_UL_BoneList",
            "",
            pbr,
            "bones",
            pbr,
            "bones_index",
        )

        layout.separator()

        row = layout.row(align=True)
        row.operator("pbr.load_bones", text="Reload", icon="IMPORT")
        row.operator(
            "pbr.rename_selected", text="Rename Selected", icon="OBJECT_DATAMODE"
        )

        layout.separator()

        layout.operator("pbr.rename_all", text="Rename All", icon="PLAY")

        layout.separator()
        layout.label(text="Press TAB for next bone")


class PBR_State(PropertyGroup):
    bones: CollectionProperty(type=PBR_BoneItem)
    bones_index: IntProperty(name="Bone Index", default=0)


class PBR_AddonPreferences(AddonPreferences):
    bl_idname = __package__

    def draw(self, context):
        layout = self.layout
        layout.label(text="Pichan Bone Renamer v1.0")


classes = (
    PBR_BoneItem,
    PBR_UL_BoneList,
    PBR_OT_LoadBones,
    PBR_OT_RenameSelected,
    PBR_OT_RenameAll,
    PBR_OT_NextBone,
    PBR_OT_PrevBone,
    PBR_PT_MainPanel,
    PBR_State,
    PBR_AddonPreferences,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.pbr_state = bpy.props.PointerProperty(type=PBR_State)

    kc = bpy.context.window_manager.keyconfigs.addon
    km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
    km.keymap_items.new("pbr.next_bone", type="TAB", value="PRESS")
    km.keymap_items.new("pbr.prev_bone", type="TAB", value="PRESS", shift=True)


def unregister():
    if hasattr(bpy.types.Scene, "pbr_state"):
        del bpy.types.Scene.pbr_state
    for cls in reversed(classes):
        try:
            bpy.utils.unregister_class(cls)
        except RuntimeError:
            pass
