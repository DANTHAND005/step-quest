import math

import bmesh
import bpy


def linear(rgb):
    return tuple(c**2.2 for c in rgb)


def darker(rgb, k=0.75):
    return tuple(c * k for c in rgb)


def lighter(rgb, k=0.35):
    return tuple(c + (1 - c) * k for c in rgb)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, rgb, rough=0.35, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*linear(rgb), 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m


def finish(obj, mat, smooth=True):
    if smooth:
        bpy.ops.object.shade_smooth()
    if mat:
        obj.data.materials.append(mat)
    return obj


def sphere(loc, r, scale=(1, 1, 1), mat=None, rot=(0, 0, 0), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.scale = scale
    return finish(obj, mat)


def cone(loc, r, depth, rot, mat, r2=0.0, verts=32):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    return finish(bpy.context.active_object, mat)


def cylinder(loc, r, depth, rot, mat, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    return finish(bpy.context.active_object, mat)


def torus(loc, major, minor, rot, mat):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor, major_segments=40, minor_segments=12, location=loc, rotation=rot
    )
    return finish(bpy.context.active_object, mat)


def box(loc, size, mat, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 4
        bpy.ops.object.modifier_apply(modifier="Bevel")
    return finish(obj, mat)


def half_torus(loc, major, minor, mat):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor, major_segments=32, minor_segments=10, rotation=(math.pi / 2, 0, 0)
    )
    obj = bpy.context.active_object
    bpy.ops.object.transform_apply(rotation=True)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.001], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    obj.location = loc
    return finish(obj, mat)


def adopt(child, parent):
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


def pivot(name, loc):
    obj = bpy.data.objects.new(name, None)
    obj.location = loc
    bpy.context.scene.collection.objects.link(obj)
    return obj


def keyframe(obj, frame, loc_z=None, rot_x=None, rot_y=None, rot_z=None):
    if loc_z is not None:
        obj.location.z = loc_z
        obj.keyframe_insert("location", index=2, frame=frame)
    for axis, value in ((0, rot_x), (1, rot_y), (2, rot_z)):
        if value is not None:
            obj.rotation_euler[axis] = value
            obj.keyframe_insert("rotation_euler", index=axis, frame=frame)


def export(path):
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_apply=True,
        export_animations=True,
        export_animation_mode="ACTIVE_ACTIONS",
        export_cameras=False,
        export_lights=False,
    )


def render(path, target=(0, 0, 0.55), cam=(0, -4.4, 1.25), size=360):
    scene = bpy.context.scene
    look = bpy.data.objects.new("Target", None)
    look.location = target
    scene.collection.objects.link(look)
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 75
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    cam_obj.location = cam
    scene.collection.objects.link(cam_obj)
    aim(cam_obj, look)
    scene.camera = cam_obj
    for name, energy, loc in (("key", 600, (-2.5, -3, 3.5)), ("fill", 250, (3, -3, 1.5))):
        light = bpy.data.lights.new(name, "AREA")
        light.energy = energy
        light.size = 3
        obj = bpy.data.objects.new(name, light)
        obj.location = loc
        scene.collection.objects.link(obj)
        aim(obj, look)
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    bg.inputs["Strength"].default_value = 0.7
    scene.world = world
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.device = "CPU"
    scene.render.resolution_x = size
    scene.render.resolution_y = size
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def aim(obj, target):
    track = obj.constraints.new("TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
