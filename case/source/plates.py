"""One Creality Print plate per colour, from the STLs next door. Rebuild: python3 plates.py   (standard library only)
One colour per plate so nothing is purged, no supports, print settings already inside each file."""
import json, os, struct, zipfile

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BED = 260   # Creality K2, 0.4 nozzle profile in Creality Print
RED, BLUE, WHITE = "#C12E1F", "#1F4FBF", "#FFFFFF"
# part: (centre x, centre y, turned over). The lid prints with its big flat face down.
PLATES = {"tree_plate_1_red": (RED, {"box_base": (60, 60, 0), "box_lid": (160, 60, 0), "tree_5_star": (50, 140, 0), "tree_6_star_foot": (110, 140, 0)}),
          "tree_plate_2_blue": (BLUE, {"tree_1_bottom": (60, 60, 0), "tree_2_middle": (165, 60, 0)}),
          "tree_plate_3_white": (WHITE, {"tree_3_top": (60, 60, 0), "tree_4_servo_cap": (130, 60, 0), "ribbon_1": (120, 130, 0), "ribbon_2": (135, 130, 0)})}
SET = {"print_sequence": "by layer", "enable_prime_tower": "0", "enable_support": "0", "layer_height": "0.28", "initial_layer_print_height": "0.28",
       "wall_loops": "2", "sparse_infill_density": "5%", "top_shell_layers": "3", "top_shell_thickness": "0", "bottom_shell_layers": "2",
       "wall_generator": "arachne", "brim_type": "no_brim"}

def stl(name):
    with open(os.path.join(OUT, name + ".stl"), "rb") as f:
        f.seek(80); n = struct.unpack("<I", f.read(4))[0]
        return [[struct.unpack("<3f", r[12 + 12 * k:24 + 12 * k]) for k in range(3)] for r in (f.read(50) for _ in range(n))]


def part(name, cx, cy, over):
    t = [[(x, -y, -z) if over else (x, y, z) for x, y, z in f] for f in stl(name)]
    lo = [min(v[k] for f in t for v in f) for k in range(3)]; hi = [max(v[k] for f in t for v in f) for k in range(3)]
    move = (cx - (lo[0] + hi[0]) / 2, cy - (lo[1] + hi[1]) / 2, -lo[2])
    seen, verts, tris = {}, [], []
    for f in t:
        ids = []
        for v in f:
            v = tuple(round(v[k] + move[k], 4) for k in range(3))
            if v not in seen:
                seen[v] = len(verts); verts.append(v)
            ids.append(seen[v])
        if len(set(ids)) == 3:
            tris.append(ids)
    return verts, tris, (lo[0] + move[0], lo[1] + move[1], hi[0] + move[0], hi[1] + move[1], hi[2] - lo[2])


def main():
    for plate, (colour, parts) in PLATES.items():
        objs = build = cfg = ""; boxes = {}
        for i, (name, (cx, cy, over)) in enumerate(parts.items(), 1):
            verts, tris, b = part(name, cx, cy, over)
            assert min(b[:2]) >= 3 and max(b[2:4]) <= BED - 3, "%s hangs off the bed: %s" % (name, b)
            for other, o in boxes.items():
                flat = b[2] + 3 <= o[0] or o[2] + 3 <= b[0] or b[3] + 3 <= o[1] or o[3] + 3 <= b[1]
                far = ((cx - (o[0] + o[2]) / 2) ** 2 + (cy - (o[1] + o[3]) / 2) ** 2) ** .5 >= (b[2] - b[0] + o[2] - o[0]) / 2 + 5   # two round parts
                assert flat or (name.startswith("tree_") and other.startswith("tree_") and far), "%s touches %s" % (name, other)
            boxes[name] = b
            objs += '<object id="%d" type="model" name="%s"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>' % (
                i, name, "".join('<vertex x="%g" y="%g" z="%g"/>' % v for v in verts), "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(t) for t in tris))
            build += '<item objectid="%d"/>' % i
            cfg += '<object id="%d"><metadata key="name" value="%s"/><metadata key="extruder" value="1"/></object>' % (i, name)
            print("%s: %s %.0f x %.0f x %.0f mm" % (plate, name, b[2] - b[0], b[3] - b[1], b[4]))
        with zipfile.ZipFile(os.path.join(OUT, plate + ".3mf"), "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
            z.writestr("_rels/.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
            z.writestr("3D/3dmodel.model", '<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>%s</resources><build>%s</build></model>' % (objs, build))
            z.writestr("Metadata/model_settings.config", '<?xml version="1.0" encoding="UTF-8"?><config>%s</config>' % cfg)
            z.writestr("Metadata/project_settings.config", json.dumps(dict(SET, filament_colour=[colour])))


if __name__ == "__main__":
    main()
