"""The Mega Tree's printed parts. Rebuild: blender -b -P tree_case.py   (writes ../*.stl and preview.png)
All sizes in mm. Every part is drawn the way it prints: flat on the bed, no supports (flip the lid).
Bought-part sizes, [DS] = published by a seller or maker, [EST] = typical for the part, not measured:
  KY-004 button and KY-006 buzzer boards 18.5 x 15 [DS]    SG90 body 22.8 x 12.2, ears 32.5 [DS]
  0.96" OLED board 27.3 x 27.8 [EST]                       ESP32 30 pin board about 52 x 28 [EST]"""
import bpy, bmesh, math, os
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)

def mesh(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return o

def box(x0, y0, z0, x1, y1, z1):
    v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    return mesh("box", v, [(0,1,3,2), (4,6,7,5), (0,4,5,1), (2,3,7,6), (0,2,6,4), (1,5,7,3)])

def prism(points, z0, z1, name="prism"):
    n = len(points)
    v = [(x, y, z0) for x, y in points] + [(x, y, z1) for x, y in points]
    f = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i+1) % n, (i+1) % n + n, i + n) for i in range(n)]
    return mesh(name, v, f)

def disc(r, z0, z1, x=0, y=0, n=96):
    return prism([(x + r*math.cos(2*math.pi*i/n), y + r*math.sin(2*math.pi*i/n)) for i in range(n)], z0, z1)

def boolean(a, b, op):
    m = a.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = b; m.solver = "EXACT"
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(b)
    return a
def add(a, *bs):
    for b in bs: boolean(a, b, "UNION")
    return a
def cut(a, *bs):
    for b in bs: boolean(a, b, "DIFFERENCE")
    return a

# ---- foliage tiers: hollow ribbed skirts, curved so each rim hangs out past the tier below. ----
# They just stack: a tier drops until its inside wall meets the mouth of the one under it.
# The wall is one wide line (0.6), the least filament that still stands up.
WALL, RIBS, FLARE, N, CURVE = 0.6, 10, 0.07, 160, 1.8
TIERS = {"tree_1_bottom": (44, 26, 38), "tree_2_middle": (37, 23, 32), "tree_3_top": (31, 20.5, 29)}   # rim, mouth, height

def radius(spec, t):
    r1, rt, _ = spec
    return rt + (r1 - rt) * (1 - t) ** CURVE, FLARE * (1 - t)

def seat(upper, mouth):
    """Height up the upper tier where its ribs' inside first meets a mouth of this radius."""
    for i in range(1000, -1, -1):
        r, a = radius(upper, i / 1000)
        if r * (1 - a) - WALL >= mouth: return upper[2] * i / 1000
    return 0.0

def tier(name, spec, rows=32):
    h = spec[2]
    def ring(z, inset):
        r, a = radius(spec, z / h)
        return [((r*(1 + a*math.cos(RIBS*th)) - inset) * math.cos(th),
                 (r*(1 + a*math.cos(RIBS*th)) - inset) * math.sin(th), z)
                for th in (2*math.pi*i/N for i in range(N))]
    verts = []
    for inset in (0, WALL):
        for k in range(rows + 1): verts += ring(h * k / rows, inset)
    idx = lambda s, k, i: s * (rows + 1) * N + k * N + i % N
    faces = []
    for s in (0, 1):
        faces += [(idx(s,k,i), idx(s,k,i+1), idx(s,k+1,i+1), idx(s,k+1,i)) for k in range(rows) for i in range(N)]
    for k in (0, rows):
        faces += [(idx(0,k,i), idx(0,k,i+1), idx(1,k,i+1), idx(1,k,i)) for i in range(N)]
    return mesh(name, verts, faces)

# ---- servo cap: pushes into the top tier's mouth; the SG90 pushes into it ----
def servo_cap():
    c = disc(22.6, 0, 1.6)                                     # flange on the rim
    ring = disc(19.7, 1.5, 4.6); cut(ring, disc(18.7, 1, 6))   # plug into the top tier
    add(c, ring)
    for a in (45, 135, 225, 315):                              # grip bumps: 0.1 mm tight in the mouth
        add(c, disc(0.6, 1.5, 4.0, 19.4*math.cos(math.radians(a)), 19.4*math.sin(math.radians(a)), 24))
    add(c, box(-7.4, -7.4, 1.5, 18.0, 7.4, 6.0))              # collar that holds the body
    cut(c, box(-6.4, -6.4, -1, 17.0, 6.4, 8))                  # SG90 body 22.8 x 12.2, shaft at the centre
    cut(c, box(-7.6, -2.8, -1, 18.2, 2.8, 8))                  # room for the lead as the body goes through
    for x in (-2.0, 12.0):                                     # crush ribs: 12.1 across, the servo pushes in
        for y in (-6.55, 6.55):
            add(c, disc(0.5, 0, 6.0, x, y, 24))
    return c

# ---- star and its foot (a bar that takes the SG90's two-arm horn underneath) ----
STAR_R, STAR_T = 20, 2.6
def star():
    pts = []
    for i in range(10):
        a = math.radians(90 + 36 * i); r = STAR_R if i % 2 == 0 else 9
        pts.append((r * math.cos(a), r * math.sin(a)))
    s = prism(pts, 0, STAR_T, "star")
    return add(s, box(-4, -20, 0, 4, -6, STAR_T))              # tab into the foot

def star_foot():
    f = box(-19, -4.8, 0, 19, 4.8, 6)
    cut(f, box(-4.06, -1.34, 3.0, 4.06, 1.34, 8))                                  # tab slot, a push fit
    cut(f, disc(3.9, -1, 2.3), box(-17.5, -2.9, -1, 17.5, 2.9, 2.3))               # horn pocket, bed side
    for a in (90, 215, 325):                                                       # grip the horn's 7 mm hub
        add(f, disc(0.5, 0, 2.3, 3.93*math.cos(math.radians(a)), 3.93*math.sin(math.radians(a)), 24))
    return f

# ---- base: a small gift box. Screen on the front, button right, sound slots right, USB out the back left.
# Inside, no screws: ESP32 stands on its long edge against the left wall (pins pointing in), OLED slides
# into the front rails, button drops into the floor groove on the right, buzzer lies on the floor.
WI, DI, H, T, FLOOR = 82.0, 80.0, 34.0, 0.9, 0.84
LID_T = 1.12                                               # the lid sits flush inside the top of the walls
W, D = WI + 2*T, DI + 2*T
OLED_LEDGE = 2.5                                           # bottom edge of the OLED board
def base():
    b = box(-W/2, -D/2, 0, W/2, D/2, H)
    cut(b, box(-WI/2, -DI/2, FLOOR, WI/2, DI/2, H+2))
    front = -DI/2
    zc = OLED_LEDGE + 13.9                                 # OLED board centre (27.3 x 27.8)
    cut(b, box(-12.75, -D/2-1, zc+1-8.5, 12.75, front+0.5, zc+1+8.5))             # window, roomy on purpose
    for s in (-1, 1):                                      # slide the OLED down these
        x0, x1 = sorted((s*14.25, s*15.6)); add(b, box(x0, front-0.1, FLOOR-0.1, x1, front+4.4, zc+12))
        x0, x1 = sorted((s*12.9, s*14.5)); add(b, box(x0, front+3.4, FLOOR-0.1, x1, front+4.4, zc+12))
    add(b, box(-14.3, front-0.1, FLOOR-0.1, 14.3, front+3.5, OLED_LEDGE))
    # KY-004 (18.5 x 15) stands on its long edge: strip on the wall side, a short stop behind it
    right = WI/2; y0 = 13.0; by, bz = y0 + 9.25, FLOOR + 7.5
    hole = disc(5.5, -3, 3); hole.data.transform(Matrix.Rotation(math.pi/2, 4, "Y"))
    hole.data.transform(Matrix.Translation((right + T/2, by, bz)))
    cut(b, hole)
    add(b, box(right-4.0, y0, FLOOR-0.1, right+0.1, y0+18.8, FLOOR+1.8))
    add(b, box(right-6.85, y0+9, FLOOR-0.1, right-5.65, y0+18.8, FLOOR+5.0))
    for i in range(3):                                     # buzzer sound slots
        cut(b, box(WI/2-1, -22+i*7, 9, W/2+1, -19+i*7, 26))
    z1 = H - LID_T
    for sx in (-1, 1):
        for sy in (-1, 1):                                 # corner ledges with 45 degree undersides, no supports
            x, y = sx*WI/2, sy*DI/2
            pts = [(x + sx*0.1, y + sy*0.1), (x - sx*5, y + sy*0.1), (x + sx*0.1, y - sy*5)]
            v = [(px_, py_, z1) for px_, py_ in pts] + [(x + sx*0.1, y + sy*0.1, z1 - 5)]
            add(b, mesh("ledge", v, [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)])) if not (sx < 0 and sy > 0) else None
    for sx in (-1, 1):
        for y in (-18, 8):                                 # grip bumps on the side walls
            add(b, disc(0.6, z1, H - 0.2, sx*(WI/2 + 0.35), y, 24))
    for s in (-1, 1):                                      # bumps press the screen flat to the window
        add(b, disc(0.6, FLOOR, zc+10, s*13.4, front+3.6, 24))
    wall = -WI/2                                           # ESP32 board: its two ends push into short grooves
    for y0_, y1_ in ((DI/2-1.5, DI/2), (DI/2-53.0, DI/2-50.0)):   # open ended, so board length doesn't matter
        add(b, box(wall-0.1, y0_, FLOOR-0.1, wall+3.35, y1_, FLOOR+4.5))
        add(b, box(wall+5.0, y0_, FLOOR-0.1, wall+6.2, y1_, FLOOR+4.5))
        add(b, box(wall-0.1, y0_, FLOOR-0.1, wall+6.2, y1_, FLOOR+0.1))
    for x0_, x1_ in ((0.8, 1.95), (17.1, 18.25)):          # buzzer board (15 x 18.5) pushes down between these
        for y0_, y1_ in ((10.6, 15.0), (25.0, 29.4)):
            add(b, box(x0_, y0_, FLOOR-0.1, x1_, y1_, FLOOR+3.5))
    for x in (-24, 24):                                    # the ribbons' pegs
        for z in (7, 27):
            h = disc(1.0, -2, 2, 0, 0, 24); h.data.transform(Matrix.Rotation(math.pi/2, 4, "X"))
            h.data.transform(Matrix.Translation((x, -D/2 + T/2, z))); cut(b, h)
    cut(b, box(-WI/2, DI/2-1, 5, -WI/2+15, D/2+1, H+2))    # USB cable slot, open at the top, back left
    return b

def lid():
    l = box(-WI/2+0.1, -DI/2+0.1, 0, WI/2-0.1, DI/2-0.1, LID_T)
    cut(l, box(-WI/2-1, DI/2-3, -1, -WI/2+15.3, DI/2+1, 4))    # USB corner
    low = TIERS["tree_1_bottom"]; r, a = radius(low, 3.0 / low[2])
    spigot = disc(r*(1 - a) - WALL - 0.15, LID_T - 0.1, LID_T + 3.0)   # the bottom tier pushes down over this
    cut(spigot, disc(r*(1 - a) - WALL - 1.15, 0, 9))
    add(l, spigot)
    return cut(l, disc(22, -1, 6))                             # under the tree: saves filament, wires go up

def ribbon():
    r = box(-3, -15, 0, 3, 15, 0.84)                       # flat on the bed, pegs up
    for y in (-10, 10):
        add(r, disc(1.02, 0.7, 2.4, 0, y, 24))
    return r

parts = {n: tier(n, a) for n, a in TIERS.items()}
parts.update(tree_4_servo_cap=servo_cap(), tree_5_star=star(), tree_6_star_foot=star_foot(), box_base=base(), box_lid=lid(),
             ribbon_1=ribbon(), ribbon_2=ribbon())

report = []
for name, o in parts.items():
    o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    bad = sum(1 for e in bm.edges if not e.is_manifold); vol = abs(bm.calc_volume()) / 1000
    bm.free()
    d = o.dimensions
    report.append(f"{name}: {d.x:.0f} x {d.y:.0f} x {d.z:.0f} mm, {vol:.1f} cm3, open edges {bad}")
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, name + ".stl"), export_selected_objects=True)
print("\n".join(report))

# ---- fit check: every module with its jumper plugs, placed in the box. Any overlap with plastic fails. ----
front, right, F = -DI/2, WI/2, FLOOR
MODULES = {   # name: (x0, y0, z0, x1, y1, z1)
    "oled board":    (-13.65, front+0.05, OLED_LEDGE+0.01, 13.65, front+2.9, OLED_LEDGE+27.8),
    "oled jumpers":  (-6, front+2.9, 24, 6, front+28, 30.3),
    "esp32 pcb":     (-WI/2+3.4, DI/2-51.9, F+0.11, -WI/2+4.98, DI/2-0.05, F+28.5),
    "esp32 parts":   (-WI/2+0.1, DI/2-46, F+5, -WI/2+3.4, DI/2-4, F+24),
    "esp32 jumpers": (-WI/2+5, DI/2-44, F+0.01, -WI/2+32, DI/2-8, F+28.5),
    "button board":  (right-5.6, 13.2, F+0.01, right-4.01, 31.7, F+15),
    "button switch": (right-4.01, 19.25, F+4.5, right-0.01, 25.25, F+10.5),
    "button jumpers":(right-9, -5, F+1, right-4.1, 13.2, F+14),
    "buzzer board":  (2.02, 10.7, F+0.01, 17.02, 29.2, F+11),
    "buzzer jumpers":(4, -11, F+0.01, 15, 10.7, F+11),
}
bad = []
for n, m in MODULES.items():
    probe = box(*m); b2 = parts["box_base"].copy(); b2.data = parts["box_base"].data.copy(); bpy.context.collection.objects.link(b2)
    boolean(probe, b2, "INTERSECT")
    bm = bmesh.new(); bm.from_mesh(probe.data); v = abs(bm.calc_volume()) if bm.faces else 0.0; bm.free()
    if v > 0.5: bad.append(f"{n} hits the box ({v:.0f} mm3)")
    if m[5] > H - LID_T: bad.append(f"{n} hits the lid")
    bpy.data.objects.remove(probe)
names_m = list(MODULES)
for i, a_ in enumerate(names_m):
    for b_ in names_m[i+1:]:
        A, B = MODULES[a_], MODULES[b_]
        if all(min(A[k+3], B[k+3]) - max(A[k], B[k]) > 0.02 for k in range(3)): bad.append(f"{a_} overlaps {b_}")
print("fit check: OK, mm checked for", len(MODULES), "modules" if not bad else "") if not bad else print("fit check FAILED:", bad)

# ---- preview: the assembled tree ----
def mat(rgb):
    m = bpy.data.materials.new("m"); m.diffuse_color = (*rgb, 1); return m
red, blue, white, black = mat((0.5,0.02,0.02)), mat((0.02,0.08,0.45)), mat((0.8,0.8,0.8)), mat((0,0,0))   # the four he owns (ops/3d-printing.md)
def put(name, x=0, y=0, z=0, m=blue):
    o = parts[name]; o.location = (x, y, z); o.data.materials.clear(); o.data.materials.append(m)
put("box_base", m=red)
for i, sx in enumerate((-24, 24), 1):
    parts[f"ribbon_{i}"].rotation_euler = (math.pi/2, 0, 0); put(f"ribbon_{i}", x=sx, y=-D/2, z=H/2, m=white)
lz = H
put("box_lid", z=H - LID_T, m=red)
names = list(TIERS)
z = lz; put(names[0], z=z)
for low, up in zip(names, names[1:]):
    z += TIERS[low][2] - seat(TIERS[up], TIERS[low][1])
    put(up, z=z, m=white if up == names[-1] else blue)
    print(f"{up} rim sits {z - lz:.0f} mm above the lid")
top = z + TIERS[names[-1]][2]
o = parts["tree_4_servo_cap"]; o.rotation_euler = (math.pi, 0, 0); put("tree_4_servo_cap", z=top + 1.6, m=white)
servo = box(-6, -6, top - 6, 16.5, 6, top + 8); servo.data.materials.append(blue)
put("tree_6_star_foot", z=top + 8, m=red)
o = parts["tree_5_star"]; o.rotation_euler = (math.pi/2, 0, 0); put("tree_5_star", y=1.3, z=top + 8 + 3 + 20, m=red)
screen = box(-11, -D/2 + 0.2, 12, 11, -D/2 + 0.6, 24); screen.data.materials.append(black)
cam = bpy.data.cameras.new("c"); cam.lens = 70
c = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(c)
target = Vector((0, 0, 78)); c.location = target + Vector((140, -430, 105))
c.rotation_euler = (target - c.location).to_track_quat("-Z", "Y").to_euler()
sc = bpy.context.scene; sc.camera = c; sc.render.engine = "BLENDER_WORKBENCH"
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.82, 0.82, 0.8); sc.view_settings.view_transform = "Standard"
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.show_cavity = True
sc.render.resolution_x, sc.render.resolution_y = 800, 1000; sc.render.film_transparent = False
sc.render.filepath = os.path.join(HERE, "preview.png"); bpy.ops.render.render(write_still=True)

# ---- two more views: the parts pulled apart, and where everything sits inside the box ----
def shot(path, at, frm, res, lens=70):
    cam.lens = lens; c.location = Vector(at) + Vector(frm)
    c.rotation_euler = (Vector(at) - c.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = os.path.join(HERE, path); bpy.ops.render.render(write_still=True)

home = {o: o.location.copy() for o in sc.collection.all_objects}
def lift(o, dz): o.location.z += dz
for n, dz in (("box_lid", 45), ("tree_1_bottom", 75), ("tree_2_middle", 105), ("tree_3_top", 135), ("tree_4_servo_cap", 162), ("tree_6_star_foot", 190), ("tree_5_star", 205)):
    lift(parts[n], dz)
lift(servo, 175); lift(screen, 0)
shot("exploded.png", (0, 0, 165), (260, -800, 260), (800, 1300))
for o, l in home.items(): o.location = l
for o in list(sc.collection.all_objects):
    if o.type == "MESH" and o.name != "box_base": bpy.data.objects.remove(o)
pcb, wire, gold = mat((0.01, 0.12, 0.3)), mat((0.15, 0.15, 0.15)), mat((0.85, 0.55, 0.05))
for n, m in MODULES.items():
    if n == "button switch": colour = red
    elif "jumpers" == n.split()[-1]: colour = wire
    else: colour = pcb
    d = box(*m); d.data.materials.append(colour)
shot("inside.png", (0, 0, 8), (0, -130, 300), (1000, 1000), 80)

# Blender writes the date and file name into its PNGs; keep the pictures only.
import struct
for n in ("preview.png", "exploded.png", "inside.png"):
    p = os.path.join(HERE, n); raw = open(p, "rb").read(); out, i = raw[:8], 8
    while i < len(raw):
        ln = struct.unpack(">I", raw[i:i+4])[0]; kind = raw[i+4:i+8]
        if kind not in (b"tEXt", b"zTXt", b"iTXt", b"tIME"): out += raw[i:i+12+ln]
        i += 12 + ln
    open(p, "wb").write(out)
