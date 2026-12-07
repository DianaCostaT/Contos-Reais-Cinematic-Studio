import bpy, sys, json, math, pathlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent))
from engine.trajectory import sample
manifest,target=sys.argv[sys.argv.index("--")+1:]
d=json.loads(pathlib.Path(manifest).read_text(encoding="utf-8"))
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT"
scene.render.resolution_x=d["width"]; scene.render.resolution_y=d["height"]; scene.render.resolution_percentage=100
scene.render.fps=d["fps"]; scene.frame_start=1; scene.frame_end=round(d["duration"]*d["fps"])
scene.view_settings.view_transform="AgX"
def mat(name,color,metal=0,rough=.4):
    m=bpy.data.materials.new(name); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
    return m
metal=mat("Aircraft aluminum",(.58,.65,.7),.8,.28)
glass=mat("Cockpit",(.025,.065,.09),.35,.15)
water=mat("Ocean",(.014,.075,.11),.25,.23)
root=bpy.data.objects.new("Aircraft",None); scene.collection.objects.link(root)
def shape(name,loc,scale,m,kind="sphere",parent=root):
    if kind=="sphere": bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=loc)
    else: bpy.ops.mesh.primitive_cube_add(size=2,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(m); o.parent=parent
    for p in o.data.polygons: p.use_smooth=kind=="sphere"
    return o
model=d["aircraft"].get("model")
if model:
    p=(pathlib.Path(manifest).parent/model).resolve()
    before=set(bpy.data.objects)
    if p.suffix.lower() in (".glb",".gltf"): bpy.ops.import_scene.gltf(filepath=str(p))
    elif p.suffix.lower()==".obj": bpy.ops.wm.obj_import(filepath=str(p))
    elif p.suffix.lower()==".fbx": bpy.ops.import_scene.fbx(filepath=str(p))
    else: raise ValueError("Unsupported model")
    imported=set(bpy.data.objects)-before
    for o in imported:
        if o.parent not in imported: o.parent=root
else:
    shape("Fuselage",(0,0,0),(.48,2.1,.52),metal)
    shape("High wing",(0,.3,.43),(3.1,.52,.085),metal)
    shape("Cabin",(0,.45,.37),(.45,.65,.3),glass)
    shape("Tailplane",(0,-1.7,.1),(1,.42,.065),metal)
    shape("Fin",(0,-1.65,.43),(.075,.48,.65),metal)
    prop=shape("Propeller",(0,2.15,0),(.08,.035,.94),metal)
    prop.rotation_euler.y=0; prop.keyframe_insert(data_path="rotation_euler",frame=1)
    prop.rotation_euler.y=math.tau*scene.frame_end/3; prop.keyframe_insert(data_path="rotation_euler",frame=scene.frame_end)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120,y_subdivisions=120,size=180,location=(0,12,0))
sea=bpy.context.object; sea.data.materials.append(water)
tex=bpy.data.textures.new("Wave texture",type="CLOUDS"); tex.noise_scale=2
mod=sea.modifiers.new("Wave displacement","DISPLACE"); mod.texture=tex; mod.strength=.6
for v in sea.data.polygons: v.use_smooth=True
scene.world.color=(.12,.15,.22)
bpy.ops.object.light_add(type="SUN",location=(10,-10,20)); sun=bpy.context.object; sun.rotation_euler=(.65,-.45,-.5); sun.data.energy=2.2; sun.data.angle=.12
bpy.ops.object.camera_add(); cam=bpy.context.object; scene.camera=cam; cam.data.lens=37
offsets={"chase":Vector((4,-9,3)),"side":Vector((11,0,2)),"front":Vector((3,10,2)),"wide":Vector((15,-18,8))}
for frame in range(1,scene.frame_end+1):
    t=(frame-1)/scene.render.fps
    pos=Vector(sample(d["aircraft"]["path"],t)); ahead=Vector(sample(d["aircraft"]["path"],min(t+.05,d["duration"])))
    delta=ahead-pos
    root.location=pos
    if delta.length>.0001: root.rotation_euler=delta.to_track_quat("Y","Z").to_euler()
    root.keyframe_insert(data_path="location",frame=frame); root.keyframe_insert(data_path="rotation_euler",frame=frame)
    shot=next(s for s in d["shots"] if s["start"]<=t<s["end"])
    cam.location=pos+offsets[shot["camera"]]
    cam.rotation_euler=(pos-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.keyframe_insert(data_path="location",frame=frame); cam.keyframe_insert(data_path="rotation_euler",frame=frame)
scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4"; scene.render.ffmpeg.codec="H264"
scene.render.filepath=str(pathlib.Path(target).with_suffix(""))
scene.render.use_file_extension=True
# Blender appends frame range to animation output; rename verified generated file.
bpy.ops.render.render(animation=True)
base=pathlib.Path(target).with_suffix("")
generated=base.parent/(base.name+f"{scene.frame_start:04d}-{scene.frame_end:04d}.mp4")
if generated.exists(): generated.replace(target)
