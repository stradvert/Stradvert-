"""Bar chart rise in Blender (bpy), 16:9 or 9:16. Heights come from the numbers, baseline zero.
Usage: python3 bar_rise.py spec.json out_dir [--still FRAME] [--frames A-B] [--samples N]"""
import bpy, json, math, sys, os
from mathutils import Vector

args = sys.argv[1:]
spec = json.load(open(args[0])); out = os.path.abspath(args[1]); os.makedirs(out, exist_ok=True)
def opt(name, default=None):
    return args[args.index(name) + 1] if name in args else default

FPS = 30
W, H = spec.get('size', [1920, 1080])
YEL = spec.get('accent', [0.988, 0.937, 0.0])

bpy.ops.wm.read_factory_settings(use_empty=True)
FONT_SANS = bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf')
FONT_BOLD = bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-Bold.otf')
FONT_LIGHT = bpy.data.fonts.load('/usr/share/fonts/opentype/inter/InterDisplay-Light.otf')
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.device = 'CPU'
s.render.resolution_x, s.render.resolution_y = W, H
s.render.fps = FPS
s.frame_start, s.frame_end = 1, int(spec.get('seconds', 5) * FPS)
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.03
s.cycles.samples = int(opt('--samples', 96))
s.cycles.use_denoising = True
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 1; s.cycles.glossy_bounces = 2; s.cycles.transmission_bounces = 0; s.cycles.volume_bounces = 0
s.cycles.sample_clamp_indirect = 4
s.render.use_persistent_data = True
s.view_settings.view_transform = 'Standard'   # exact brand yellow
s.view_settings.look = 'None'
s.render.image_settings.file_format = 'PNG'
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.5

def mat(name, color, rough=0.5, metal=0.0, emit=None, estr=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    return m, b

def noisy(m, bsdf, scale=40.0, lo=0.35, hi=0.6):
    """Break up roughness so a surface does not read as plastic."""
    nt = m.node_tree
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = lo; r.inputs['To Max'].default_value = hi
    nt.links.new(n.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs['Result'], bsdf.inputs['Roughness'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.05
    nt.links.new(n.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

# ---- set: a sweep (floor curving into a back wall), not a 3D demo on black
import bmesh
me = bpy.data.meshes.new('sweep'); bm = bmesh.new()
prof = []
for i in range(0, 13):                       # floor from front to the curve
    prof.append((-14 + i * 1.5, 0.0))
R = 4.0
for k in range(1, 17):                       # quarter circle
    a = k / 16 * math.pi / 2
    prof.append((4 + R * math.sin(a), R - R * math.cos(a)))
for k in range(1, 6):
    prof.append((4 + R, R + k * 3.0))
xs = [-30, 30]
verts = [[bm.verts.new((x, y, z)) for (y, z) in prof] for x in xs]
for j in range(len(prof) - 1):
    bm.faces.new((verts[0][j], verts[0][j + 1], verts[1][j + 1], verts[1][j]))
bm.to_mesh(me); bm.free()
sweep = bpy.data.objects.new('sweep', me); s.collection.objects.link(sweep)
for p in me.polygons: p.use_smooth = True
m_set, b_set = mat('set', spec.get('set_color', [0.035, 0.037, 0.042]), rough=0.45)
noisy(m_set, b_set, 25, 0.3, 0.55)
sweep.data.materials.append(m_set)

# ---- bars
bars = spec['bars']; vmax = max(b['value'] for b in bars)
HMAX = spec.get('hmax', 3.7); GAP = spec.get('gap', 1.15); BW = spec.get('bar_w', 0.78)
x0 = spec.get('x0', -1.0)
PL = spec.get('plinth', 0.55)   # the bars stand on a plinth: its top is zero
m_dim, b_dim = mat('dim', [0.20, 0.21, 0.23], rough=0.35, coat=0.6)
m_acc, b_acc = mat('acc', YEL, rough=0.2, emit=YEL, estr=0.32, coat=1.0)
noisy(m_acc, b_acc, 60, 0.14, 0.26)
m_lbl, _ = mat('lbl', [1, 1, 1], emit=[1, 1, 1], estr=1.4)
m_sub, _ = mat('sub', [0.62, 0.64, 0.68], emit=[0.62, 0.64, 0.68], estr=0.9)
m_vacc, _ = mat('vacc', YEL, emit=YEL, estr=1.6)

def text(body, font, size, loc, m, align='CENTER', name=None):
    cu = bpy.data.curves.new(name or 'txt', 'FONT'); cu.body = body; cu.font = font
    cu.size = size; cu.align_x = align; cu.align_y = 'BOTTOM'; cu.extrude = 0.004
    ob = bpy.data.objects.new(name or 'txt', cu); s.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = (math.radians(90), 0, 0)
    ob.data.materials.append(m)
    return ob

def key_scale(ob, f0, dur, target_z):
    """Rise from zero, overshoot about 6 percent, settle (eased)."""
    ob.scale = (1, 1, 0.0001); ob.keyframe_insert('scale', frame=f0)
    ob.scale = (1, 1, target_z * 1.06); ob.keyframe_insert('scale', frame=f0 + int(dur * 0.75))
    ob.scale = (1, 1, target_z); ob.keyframe_insert('scale', frame=f0 + dur)

def key_vis(ob, f_on, f_off=None):
    ob.hide_render = True; ob.keyframe_insert('hide_render', frame=1)
    ob.hide_render = False; ob.keyframe_insert('hide_render', frame=f_on)
    if f_off:
        ob.hide_render = True; ob.keyframe_insert('hide_render', frame=f_off)

def fmt(v, cur):
    return f"{cur}{math.floor(v):,}"

# ---- plinth: a dark slab under the bars with a thin bright top edge; labels sit on its face
PD = BW + 0.5
x_a, x_b = x0 - BW / 2 - 0.45, x0 + (len(bars) - 1) * GAP + BW / 2 + 0.45
bpy.ops.mesh.primitive_cube_add(size=1, location=((x_a + x_b) / 2, 0, PL / 2))
pl = bpy.context.active_object; pl.name = 'plinth'; pl.dimensions = (x_b - x_a, PD, PL)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
pb = pl.modifiers.new('bev', 'BEVEL'); pb.width = 0.012; pb.segments = 3
m_pl, b_pl = mat('plinth', [0.03, 0.032, 0.036], rough=0.3, coat=0.5); noisy(m_pl, b_pl, 80, 0.25, 0.4)
pl.data.materials.append(m_pl)
bpy.ops.mesh.primitive_cube_add(size=1, location=((x_a + x_b) / 2, -PD / 2 + 0.004, PL - 0.004))
ed = bpy.context.active_object; ed.name = 'edge'; ed.dimensions = (x_b - x_a - 0.02, 0.008, 0.008)
m_ed, _ = mat('edge', [1, 1, 1], emit=[1, 0.97, 0.85], estr=3.0); ed.data.materials.append(m_ed)

order = sorted(range(len(bars)), key=lambda i: bars[i].get('order', i))
f_start = int(spec.get('rise_start', 0.6) * FPS)
stagger = int(spec.get('stagger', 0.18) * FPS)
dur_small = int(0.5 * FPS)
tops = []
for rank, i in enumerate(order):
    b = bars[i]; acc = b.get('accent', False)
    h = HMAX * b['value'] / vmax                    # baseline zero, honest ratio
    x = x0 + i * GAP
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, PL))
    ob = bpy.context.active_object; ob.name = f"bar_{i}"
    ob.data.transform(__import__('mathutils').Matrix.Translation((0, 0, 0.5)))
    ob.dimensions = (BW, BW, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = ob.modifiers.new('bev', 'BEVEL'); bev.width = min(0.03, max(h, 0.002) * 0.3); bev.segments = 3
    bev.limit_method = 'NONE'
    ob.data.materials.append(m_acc if acc else m_dim)
    f0 = f_start + rank * stagger + (int(spec.get('accent_wait', 0.35) * FPS) if acc else 0)
    dur = int(spec.get('accent_rise', 1.2) * FPS) if acc else dur_small
    key_scale(ob, f0, dur, h)
    # name under the bar
    # value rides the top of the bar: an empty keyed like the bar's top, texts parented to it.
    # The number shown follows the bar's real height frame by frame, never above the final value.
    top = bpy.data.objects.new(f"top_{i}", None); s.collection.objects.link(top)
    top.location = (x, -BW / 2 - 0.05, PL); top.keyframe_insert('location', frame=f0)
    top.location = (x, -BW / 2 - 0.05, PL + h * 1.06); top.keyframe_insert('location', frame=f0 + int(dur * 0.75))
    top.location = (x, -BW / 2 - 0.05, PL + h); top.keyframe_insert('location', frame=f0 + dur)
    shown = []
    for f in range(f0 + 2, f0 + dur + 1):
        s.frame_set(f)
        r = min(1.0, ob.scale.z / max(h, 1e-6))
        v = b['value'] if f >= f0 + int(dur * 0.75) else b['value'] * r
        txt = fmt(v, spec.get('currency', ''))
        if not shown or shown[-1][1] != txt:
            shown.append((f, txt))
    stride = max(1, len(shown) // (14 if acc else 5))
    shown = shown[::stride][:-1] + [shown[-1]] if len(shown) > 1 else shown
    if shown[-1][1] != fmt(b['value'], spec.get('currency', '')):
        shown.append((f0 + dur, fmt(b['value'], spec.get('currency', ''))))
    for k, (fk, txt) in enumerate(shown):
        tt = text(txt, FONT_BOLD if acc else FONT_SANS, 0.34 if acc else 0.24, (0, 0, 0.12),
                  m_vacc if acc else m_lbl, name=f"val_{i}_{k}")
        tt.parent = top; tt.location = (0, 0, 0.12)
        nxt = shown[k + 1][0] if k < len(shown) - 1 else None
        key_vis(tt, fk, nxt)
    tops.append((x, h))

# ---- group labels under the bars, standing on the floor in front of them
for g in spec.get('groups', []):
    xs_ = [x0 + i * GAP for i in g['bars']]
    gl = text(g['label'], FONT_SANS, 0.19, (sum(xs_) / len(xs_), -PD / 2 - 0.006, PL * 0.36), m_vacc if g.get('accent') else m_sub, name='grp')
    key_vis(gl, int(g.get('at', 0.4) * FPS))

# ---- title: light serif-like display line with a bold sans line beneath (house rule), off-centre
tx, tz = spec.get('title_pos', [-4.7, 4.35])
t1 = text(spec['title'], FONT_LIGHT, 0.5, (tx, 0.2, tz), m_lbl, align='LEFT', name='title')
t2 = text(spec['subtitle'], FONT_BOLD, 0.24, (tx, 0.2, tz - 0.48), m_sub, align='LEFT', name='subtitle')
key_vis(t1, 4); key_vis(t2, 10)

# ---- light: key from upper left, rim from behind, a little fill; thin haze
def area(name, loc, rot, size, power, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.energy = power; d.color = color
    o = bpy.data.objects.new(name, d); s.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o
k = area('key', (-6, -6, 7), (math.radians(48), 0, math.radians(-42)), 4, spec.get('key_w', 700), (1.0, 0.95, 0.88))
r = area('rim', (tops[-1][0] + 2.2, 2.2, 4.5), (math.radians(-70), math.radians(0), math.radians(150)), 1.5, spec.get('rim_w', 500), (0.85, 0.9, 1.0))
f = area('fill', (0, -12, 1.5), (math.radians(85), 0, 0), 8, spec.get('fill_w', 160), (0.8, 0.85, 1.0))
for o in (k, r, f): o.visible_camera = False
sd = bpy.data.lights.new('pool', 'SPOT'); sd.energy = spec.get('pool_w', 2500); sd.spot_size = math.radians(38); sd.spot_blend = 1.0
sd.color = (0.75, 0.8, 0.9); po = bpy.data.objects.new('pool', sd); s.collection.objects.link(po)
po.location = (spec.get('pool_x', 1.5), -1.0, 9.5)
pt = bpy.data.objects.new('pool_t', None); s.collection.objects.link(pt); pt.location = (spec.get('pool_x', 1.5), 8.2, 2.0)
pc = po.constraints.new('TRACK_TO'); pc.target = pt; pc.track_axis = 'TRACK_NEGATIVE_Z'; pc.up_axis = 'UP_Y'
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0
if spec.get('haze', 0) > 0:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 2, 4)); hz = bpy.context.active_object; hz.name = 'haze'
    hz.dimensions = (30, 24, 9)
    mh = bpy.data.materials.new('haze'); mh.use_nodes = True; nt = mh.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = spec.get('haze', 0.012)
    nt.links.new(vol.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    hz.data.materials.append(mh)
    s.cycles.volume_step_rate = 4.0

# ---- camera: long lens, near square-on, one slow eased push with a small drift
cd = bpy.data.cameras.new('cam'); cd.lens = spec.get('lens', 85); cd.sensor_width = 36
cam = bpy.data.objects.new('cam', cd); s.collection.objects.link(cam); s.camera = cam
tgt = bpy.data.objects.new('tgt', None); s.collection.objects.link(tgt); tgt.location = spec.get('target', [0.2, 0, 2.5])
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
p0, p1 = spec.get('cam_from', [-1.0, -27.5, 2.7]), spec.get('cam_to', [0.6, -25.0, 2.5])
cam.location = p0; cam.keyframe_insert('location', frame=1)
cam.location = p1; cam.keyframe_insert('location', frame=s.frame_end)
cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = spec.get('fstop', 4.0)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'shot.blend'))
st = opt('--still')
if st:
    s.frame_set(int(st)); s.render.filepath = os.path.join(out, f'still_{int(st):04d}.png')
    bpy.ops.render.render(write_still=True)
fr = opt('--frames')
if fr:
    a, b = map(int, fr.split('-')); s.frame_start, s.frame_end = a, b
    s.render.filepath = os.path.join(out, 'frames', 'f_'); bpy.ops.render.render(animation=True)
