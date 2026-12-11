"""A grid of ad cards that pop in, then most of them fall and the rest light up in the accent (Blender, bpy).
For a line like "we made 12 ads, 7 died, 5 survived": the counts come from the spec, the timing from his words.
Usage: python3 card_cull.py spec.json out_dir [--still FRAME] [--frames A-B] [--samples N]
Spec: size [w, h], seconds, rows, cols, survivors [indexes], in_at, in_step (s), die_at, die_step, live_at, live_step (s)."""
import bpy, json, math, sys, os
from mathutils import Vector

args = sys.argv[1:]
spec = json.load(open(args[0])); out = os.path.abspath(args[1]); os.makedirs(out, exist_ok=True)
def opt(name, default=None):
    return args[args.index(name) + 1] if name in args else default

FPS = 30
W, H = spec.get('size', [1080, 1080])
YEL = spec.get('accent', [0.988, 0.937, 0.0])
F = lambda sec: int(round(sec * FPS)) + 1          # frame 1 is t = 0

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
s.render.resolution_x, s.render.resolution_y = W, H
s.render.fps = FPS
s.frame_start, s.frame_end = 1, int(spec.get('seconds', 5.4) * FPS)
s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.03
s.cycles.samples = int(opt('--samples', 64))
s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 1; s.cycles.glossy_bounces = 2
s.cycles.transmission_bounces = 0; s.cycles.volume_bounces = 0; s.cycles.sample_clamp_indirect = 4
s.render.use_persistent_data = True
s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
s.render.image_settings.file_format = 'PNG'
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.5


def mat(name, color, rough=0.5, emit=None, estr=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    if coat: b.inputs['Coat Weight'].default_value = coat
    b.inputs['Emission Color'].default_value = (*(emit or color), 1)
    b.inputs['Emission Strength'].default_value = estr
    return m, b


def noisy(m, bsdf, scale=40.0, lo=0.35, hi=0.6):
    nt = m.node_tree
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = lo; r.inputs['To Max'].default_value = hi
    nt.links.new(n.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs['Result'], bsdf.inputs['Roughness'])


# ---- the set: a lit sweep, never black -------------------------------------------------------------------------
import bmesh
me = bpy.data.meshes.new('sweep'); bm = bmesh.new()
prof = [(-14 + i * 1.5, 0.0) for i in range(13)]
R = 4.0
for k in range(1, 17):
    a = k / 16 * math.pi / 2; prof.append((4 + R * math.sin(a), R - R * math.cos(a)))
for k in range(1, 6): prof.append((4 + R, R + k * 3.0))
verts = [[bm.verts.new((x, y, z)) for (y, z) in prof] for x in (-30, 30)]
for j in range(len(prof) - 1):
    bm.faces.new((verts[0][j], verts[0][j + 1], verts[1][j + 1], verts[1][j]))
bm.to_mesh(me); bm.free()
sweep = bpy.data.objects.new('sweep', me); s.collection.objects.link(sweep)
for p in me.polygons: p.use_smooth = True
m_set, b_set = mat('set', spec.get('set_color', [0.035, 0.037, 0.042]), rough=0.45); noisy(m_set, b_set, 25, 0.3, 0.55)
sweep.data.materials.append(m_set)

# ---- stepped tiers, one row of cards on each ------------------------------------------------------------------
rows, cols = spec.get('rows', 3), spec.get('cols', 4)
CW, CH, CT = spec.get('card', [0.9, 1.6, 0.05])
GX = spec.get('gap', 0.26); STEP_Y, STEP_Z = spec.get('tier', [1.25, 0.95])
rowW = cols * CW + (cols - 1) * GX
m_tier, b_tier = mat('tier', [0.028, 0.03, 0.034], rough=0.32, coat=0.5); noisy(m_tier, b_tier, 80, 0.25, 0.4)
m_edge, _ = mat('edge', [1, 1, 1], emit=[1, 0.97, 0.88], estr=2.4)
for r_ in range(rows):
    z = r_ * STEP_Z; y = r_ * STEP_Y
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y + 0.2, z / 2 if z > 0 else -0.01))
    t = bpy.context.active_object; t.name = f'tier_{r_}'
    t.dimensions = (rowW + 0.9, STEP_Y + 0.4, max(z, 0.02)); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = t.modifiers.new('bev', 'BEVEL'); bv.width = 0.01; bv.segments = 3
    t.data.materials.append(m_tier)
    if z > 0:                                           # a thin bright edge on each step, in place of a halo
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y - STEP_Y / 2 + 0.006, z - 0.004))
        e = bpy.context.active_object; e.dimensions = (rowW + 0.88, 0.008, 0.008); e.data.materials.append(m_edge)

play_me = bpy.data.meshes.new('play'); bm = bmesh.new()
pv = [bm.verts.new(v) for v in [(-0.09, 0, -0.11), (-0.09, 0, 0.11), (0.12, 0, 0.0)]]
bm.faces.new(pv); bm.to_mesh(play_me); bm.free()

surv = set(spec.get('survivors', [1, 4, 6, 9, 11]))
n = rows * cols
order = list(range(n))                                   # pop-in order: front row first, left to right
dead = [i for i in order if i not in surv]
live = [i for i in order if i in surv]


def ease_keys(ob, path, idx, frames_vals, interp='BEZIER'):
    for f, v in frames_vals:
        if idx is None: setattr(ob, path, v)
        else:
            vec = list(getattr(ob, path)); vec[idx] = v; setattr(ob, path, vec)
        ob.keyframe_insert(path, index=-1 if idx is None else idx, frame=f)


def key_emit(bsdf, frames_vals, col_frames=None):
    for f, v in frames_vals:
        bsdf.inputs['Emission Strength'].default_value = v; bsdf.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    for f, c in (col_frames or []):
        bsdf.inputs['Emission Color'].default_value = (*c, 1); bsdf.inputs['Emission Color'].keyframe_insert('default_value', frame=f)


f_in, d_in = spec.get('in_at', 0.1), spec.get('in_step', 0.13)
f_die, d_die = spec.get('die_at', 2.96), spec.get('die_step', 0.1)
f_live, d_live = spec.get('live_at', 4.03), spec.get('live_step', 0.1)
for i in range(n):
    r_, c_ = divmod(i, cols)
    x = -rowW / 2 + CW / 2 + c_ * (CW + GX); y = r_ * STEP_Y; z = r_ * STEP_Z
    piv = bpy.data.objects.new(f'piv_{i}', None); s.collection.objects.link(piv); piv.location = (x, y, z)   # bottom edge: cards fall about it
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); cd = bpy.context.active_object; cd.name = f'card_{i}'
    cd.dimensions = (CW, CT, CH); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = cd.modifiers.new('bev', 'BEVEL'); bv.width = 0.035; bv.segments = 4
    cd.parent = piv; cd.location = (0, 0, CH / 2)
    mc, bc = mat(f'face_{i}', [0.05, 0.053, 0.06], rough=0.22, emit=[1, 1, 1], estr=0.0, coat=1.0)
    cd.data.materials.append(mc)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); rim = bpy.context.active_object; rim.name = f'rim_{i}'
    rim.dimensions = (CW + 0.035, CT * 0.5, CH + 0.035); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    rb = rim.modifiers.new('bev', 'BEVEL'); rb.width = 0.045; rb.segments = 4
    rim.parent = piv; rim.location = (0, 0.012, CH / 2)
    mr, br = mat(f'rim_{i}', [0.9, 0.9, 0.9], rough=0.4, emit=[1, 0.97, 0.9], estr=1.6)
    rim.data.materials.append(mr)
    pl = bpy.data.objects.new(f'play_{i}', play_me.copy()); s.collection.objects.link(pl)
    pl.parent = piv; pl.location = (0.015, -CT / 2 - 0.004, CH / 2)
    mp, bp = mat(f'play_{i}', [1, 1, 1], emit=[1, 1, 1], estr=1.8); pl.data.materials.append(mp)
    # pop in: 10 frames, about 8 percent over, settled 5 frames later
    k = order.index(i); f0 = F(f_in + k * d_in)
    ease_keys(piv, 'scale', None, [(1, (0.001,) * 3), (f0, (0.001,) * 3), (f0 + 7, (1.08,) * 3), (f0 + 12, (1.0,) * 3)])
    ease_keys(piv, 'location', 2, [(f0, z - 0.25), (f0 + 9, z)])
    if i in surv:
        j = live.index(i); f1 = F(f_live + j * d_live)
        ease_keys(piv, 'location', 1, [(f1, y), (f1 + 8, y - 0.42), (f1 + 13, y - 0.36)])
        ease_keys(piv, 'scale', None, [(f1, (1.0,) * 3), (f1 + 8, (1.07,) * 3), (f1 + 13, (1.05,) * 3)])
        key_emit(br, [(f1, 1.6), (f1 + 6, 4.2), (f1 + 13, 3.2)], [(f1, [1, 0.97, 0.9]), (f1 + 4, YEL)])
        key_emit(bp, [(f1, 1.8), (f1 + 6, 3.0)], [(f1, [1, 1, 1]), (f1 + 4, YEL)])
        key_emit(bc, [(f1, 0.0), (f1 + 8, 0.035)], [(f1, YEL)])
    else:
        j = dead.index(i); f1 = F(f_die + j * d_die)
        # falls back away from the camera: slow at first, then gravity, a small bounce flat on the step
        ease_keys(piv, 'rotation_euler', 0, [(f1, 0.0), (f1 + 6, math.radians(-14)), (f1 + 13, math.radians(-84)), (f1 + 16, math.radians(-80))])
        key_emit(br, [(f1, 1.6), (f1 + 10, 0.05)])
        key_emit(bp, [(f1, 1.8), (f1 + 8, 0.0)])

# ---- light --------------------------------------------------------------------------------------------------
def area(name, loc, rot, size, power, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.energy = power; d.color = color
    o = bpy.data.objects.new(name, d); s.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.visible_camera = False
    return o
area('key', (-6, -7, 8), (math.radians(45), 0, math.radians(-40)), 4, spec.get('key_w', 650), (1.0, 0.95, 0.88))
area('rim', (4.5, 4.0, 6.0), (math.radians(-60), 0, math.radians(140)), 2.0, spec.get('rim_w', 450), (0.85, 0.9, 1.0))
area('fill', (0, -14, 2.0), (math.radians(85), 0, 0), 8, spec.get('fill_w', 140), (0.8, 0.85, 1.0))
sd = bpy.data.lights.new('pool', 'SPOT'); sd.energy = spec.get('pool_w', 2600); sd.spot_size = math.radians(40); sd.spot_blend = 1.0
sd.color = (0.75, 0.8, 0.9); po = bpy.data.objects.new('pool', sd); s.collection.objects.link(po); po.location = (0.0, -1.0, 10.0)
pt = bpy.data.objects.new('pool_t', None); s.collection.objects.link(pt); pt.location = (0.0, 8.2, 2.6)
pc = po.constraints.new('TRACK_TO'); pc.target = pt; pc.track_axis = 'TRACK_NEGATIVE_Z'; pc.up_axis = 'UP_Y'
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0

# ---- camera: long lens, always moving, eased ------------------------------------------------------------------
cdat = bpy.data.cameras.new('cam'); cdat.lens = spec.get('lens', 70); cdat.sensor_width = 36
cam = bpy.data.objects.new('cam', cdat); s.collection.objects.link(cam); s.camera = cam
tgt = bpy.data.objects.new('tgt', None); s.collection.objects.link(tgt); tgt.location = spec.get('target', [0.0, 1.2, 1.55])
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
p0, p1 = spec.get('cam_from', [-0.8, -15.5, 5.2]), spec.get('cam_to', [0.5, -14.2, 4.7])
cam.location = p0; cam.keyframe_insert('location', frame=1)
cam.location = p1; cam.keyframe_insert('location', frame=s.frame_end)
cdat.dof.use_dof = True; cdat.dof.focus_object = tgt; cdat.dof.aperture_fstop = spec.get('fstop', 5.6)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'shot.blend'))
st = opt('--still')
if st:
    for one in st.split(','):
        s.frame_set(int(one)); s.render.filepath = os.path.join(out, f'still_{int(one):04d}.png')
        bpy.ops.render.render(write_still=True)
fr = opt('--frames')
if fr:
    a, b = map(int, fr.split('-')); s.frame_start, s.frame_end = a, b
    s.render.filepath = os.path.join(out, 'frames', 'f_'); bpy.ops.render.render(animation=True)
