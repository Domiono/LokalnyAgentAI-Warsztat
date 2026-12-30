"""Parametric civilian prop templates; the language model chooses dimensions/materials."""
import math
from creative_recipe import validate_recipe, vec, num
KINDS=("bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet","chair")
TYPES=("wood","stone","metal","fabric","solid")
def template_schema():
    s={"type":"string"}
    def n(a,b):return {"type":"number","minimum":a,"maximum":b}
    def color():return {"type":"array","items":n(0,1),"minItems":3,"maxItems":3}
    props={"kind":{"type":"string","enum":list(KINDS)},"width":n(.12,12),"depth":n(.12,5),"height":n(.15,8),"primary_color":color(),"secondary_color":color(),"surface":{"type":"string","enum":list(TYPES)}}
    return {"type":"object","properties":props,"required":list(props),"additionalProperties":False}
def expand(spec):
    if not isinstance(spec,dict) or set(spec)!=set(template_schema()["properties"]):raise ValueError("Nieprawidłowe parametry szablonu.")
    k=spec["kind"];surface=spec["surface"]
    if k not in KINDS or surface not in TYPES:raise ValueError("Nieobsługiwany rodzaj.")
    w=num(spec["width"],.12,12,"szerokość");d=num(spec["depth"],.12,5,"głębokość");h=num(spec["height"],.15,8,"wysokość")
    primary=vec(spec["primary_color"],3,0,1,"kolor");secondary=vec(spec["secondary_color"],3,0,1,"kolor")
    # Dimensions describe the complete prop, including feet, rails, handles and trim.
    mats = [
        {"id": "primary", "color": primary, "texture": surface,
         "roughness": .4 if surface == "metal" else .72, "metallic": .65 if surface == "metal" else 0},
        {"id": "secondary", "color": secondary, "texture": "metal", "roughness": .45, "metallic": .65},
    ]
    parts = []

    def add(name, x, y, z, width, depth, height, mat="primary", shape="box"):
        size = [float(q) for q in (width, depth, height)]
        parts.append({"name": name, "shape": shape, "position": [x, y, z],
                      "size": size, "rotation": [0, 0, 0], "material": mat,
                      "bevel": min(.004, min(size) * .12) if shape in ("box", "cylinder") else 0})

    steel = "secondary"
    if k == "chair":
        leg=max(.018,min(.065,min(w,d,h)*.10))
        top=max(.018,min(.045,h*.045))
        seat=h*.52
        side=(w-leg)/2
        front=(d-leg)/2
        # The rear two legs continue up as the solid backrest uprights.
        for i,sign in enumerate((-1,1)):
            add(f"front_leg_{i}",sign*side,-front,(seat-top)/2,leg,leg,seat-top,steel)
            add(f"rear_upright_{i}",sign*side,front,h/2,leg,leg,h,steel)
            add(f"side_apron_{i}",sign*side,0,seat-top-leg/2,leg,d-2*leg,leg,steel)
        add("seat",0,-leg/2,seat-top/2,w,d-leg,top)
        back_h=(h-seat)*.55
        add("backrest",0,front,h-back_h/2,w-2*leg,leg,back_h)
    elif k in ("stool", "table", "bench"):
        top = max(.018, min(.052, h * .055))
        seat = h * .52 if k == "bench" else h
        leg = max(.02, min(.07, min(w, d) * .12))
        beam = max(.016, min(.055, h * .06))
        # Wide props need intermediate frames. Keep the end overhang bounded.
        frames = max(2, min(6, math.ceil(w / 1.95) + 1))
        end = w/2 - min(.20, w*.13)
        leg_y = d/2 - min(.22, d*.14)
        step = 2*end / (frames-1)
        if k == "bench":
            count = max(3, min(5, int(d / .085)))
            gap = min(.009, d / count * .12)
            plank = (d - (count - 1) * gap) / count
            for i in range(count):
                y = -d/2 + plank/2 + i*(plank+gap)
                add(f"seat_{i}", 0, y, seat-top/2, w, plank, top)
            thickness = min(.038, d*.18)
            for i in range(2):
                add(f"back_board_{i}", 0, d/2-leg-thickness/2,
                    seat+(.43+.38*i)*(h-seat), w, thickness, (h-seat)*.32)
        else:
            add("top", 0, 0, seat-top/2, w, d, top)
        for i in range(frames):
            x = -end + i*step
            if k == "bench":
                add(f"support_{i}", x, 0, seat-top-beam/2, leg, d*.94, beam, steel)
                add(f"back_support_{i}", x, (d-leg)/2, (seat+h)/2, leg, leg, h-seat, steel)
            else:
                add(f"apron_y_{i}", x, 0, seat-top-beam/2, leg, 2*leg_y-leg, beam, steel)
            foot = seat-top-(beam if k == "bench" else 0)
            for j, sign in enumerate((-1, 1)):
                add(f"leg_{2*i+j}", x, sign*leg_y, foot/2, leg, leg, foot, steel)
                if k != "bench" and i < frames-1:
                    add(f"apron_x_{i}_{j}", x+step/2, sign*leg_y, seat-top-beam/2,
                        step-leg, leg, beam, steel)
            if d >= 1.8:
                center_leg = seat-top-beam
                add(f"center_leg_{i}", x, 0, center_leg/2, leg, leg, center_leg, steel)
            elif k == "stool" and frames <= 3:
                bar = max(.016, min(.03, leg*.6, h*.08))
                add(f"footrest_y_{i}", x, 0, h*.29, bar, 2*leg_y-leg, bar, steel)
                if i < frames-1:
                    for j, sign in enumerate((-1, 1)):
                        add(f"footrest_x_{i}_{j}", x+step/2, sign*leg_y, h*.29,
                            step-leg, bar, bar, steel)
    elif k == "crate":
        band = min(.021, min(d, h)*.14)
        strap = max(.018, w*.077)
        depth = d-2*band
        lid = min(.086, (h-2*band)*.23)
        body = h-2*band-lid
        split = band+body
        # The lid, wrapping bands and latch meet along the same horizontal seam.
        rows = max(1, min(4, int(body/.065)))
        boards = max(1, min(5, int(depth/.085)))
        for i in range(rows):
            add(f"body_{i}", 0, 0, band+(i+.5)*body/rows, w, depth, body/rows)
        for i in range(boards):
            add(f"lid_{i}", 0, -depth/2+(i+.5)*depth/boards, split+lid/2, w, depth/boards, lid)
        for i, x in enumerate((-w*.34, w*.34)):
            for j, sign in enumerate((-1, 1)):
                y = sign*(d-band)/2
                add(f"band_z_{i}_{j}", x, y, band+body/2, strap, band, body, steel)
                add(f"band_lid_{i}_{j}", x, y, split+lid/2, strap, band, lid, steel)
                add(f"band_y_{i}_{j}", x, 0, h/2+sign*(h-band)/2, strap, d, band, steel)
            add(f"hinge_{i}", (2*i-1)*w*.18, (d-band)/2, split,
                min(.07, w*.13), band, min(.048, lid*1.35), steel)
        latch = max(.04, min(.098, (h-2*band)*.34))
        add("latch", 0, (band-d)/2, split-latch*.2, max(.021, min(.082, w*.15)), band, latch, steel)
    elif k == "cabinet":
        door = max(.032, min(.042, d*.11))
        handle = max(.032, min(.045, d*.18))
        gap = min(.006, w*.04)
        cap = max(.018, min(.034, h*.05))
        toe = max(.02, min(.063, h*.08))
        depth, height = d-door-handle, h-toe-cap
        y, z = (door+handle)/2, toe+height/2
        add("plinth", 0, y, toe/2, w*.92, depth*.8, toe, steel)
        add("body", 0, y, z, w, depth, height)
        add("top", 0, handle/2, h-cap/2, w, d-handle, cap)
        pane_w, pane_h = w*.5-gap, height-min(.012, height*.08)
        stile = min(.054, pane_w*.295, pane_h*.19)
        front, trim = handle-d/2, .015
        grip_w, grip_h = min(.018, stile), max(.045, min(.165, pane_h*.32))
        for i, sign in enumerate((-1, 1)):
            x = sign*w*.25
            add(f"door_{i}", x, front+(trim+door)/2, z, pane_w, door-trim, pane_h)
            # Raised rails surround a recessed panel. Each handle is a free bar
            # with two supports, leaving space for a hand behind the grip.
            for j, side in enumerate((-1, 1)):
                add(f"stile_{i}_{j}", x+side*(pane_w-stile)/2, front+trim/2, z, stile, trim, pane_h)
                add(f"rail_{i}_{j}", x, front+trim/2, z+side*(pane_h-stile)/2,
                    pane_w-2*stile, trim, stile)
            grip_x, grip_z = sign*(gap+stile)/2, toe+height*.54
            add(f"handle_{i}", grip_x, -d/2+.008, grip_z, grip_w, .016, grip_h, steel)
            for j, side in enumerate((-1, 1)):
                add(f"standoff_{i}_{j}", grip_x, -d/2+(handle+.016)/2, grip_z+side*(grip_h-.016)/2,
                    grip_w, handle-.016, .016, steel)
    elif k == "planter":
        wall = min(.04, min(w, d, h)*.15)
        lip = min(.008, wall*.2)
        add("bottom", 0, 0, wall/2, w, d, wall)
        for i, sign in enumerate((-1, 1)):
            for label, z, height, mat, inset in (
                    ("side", h/2, h-2*wall, "primary", lip),
                    ("rim", h-wall/2, wall, steel, 0)):
                width, depth = w-2*inset, d-2*inset
                add(f"{label}_x_{i}", 0, sign*(depth-wall)/2, z, width, wall, height, mat)
                add(f"{label}_y_{i}", sign*(width-wall)/2, 0, z, wall, depth-2*wall, height, mat)
    elif k == "bollard":
        disk = min(.025, h*.055) if h >= .35 else 0
        for name, lo, hi, scale, material in (("foot", 0, .13*h, 1, steel),
                                             ("pole", .13*h, .70*h, .69, "primary"),
                                             ("band", .70*h, .82*h, .72, steel),
                                             ("cap", .82*h, h-disk, .69, "primary")):
            add(name, 0, 0, (lo+hi)/2, w*scale, d*scale, hi-lo, material, "cylinder")
        if disk:
            add("top_disk", 0, 0, h-disk/2, w*.72, d*.72, disk, steel, "cylinder")
    elif k == "streetlamp":
        base = min(d, w*.32)
        pole = max(.016, min(base*.4, .14))
        foot = min(.18, h*.16)
        housing = min(.18, h*.12)
        lens = min(.05, h*.11)
        x = (base-w)/2
        add("base", x, 0, foot/2, base, base, foot, steel, "cylinder")
        collar = min(.105, h*.04) if h >= .5 else 0
        if collar:
            diameter = min(base*.78, pole*1.48)
            add("collar", x, 0, foot+collar/2, diameter, diameter, collar, steel, "cylinder")
        add("pole", x, 0, (h+foot+collar-housing)/2, pole, pole, h-foot-collar-housing, "primary", "cylinder")
        start, end = x-pole/2, w*.14
        add("arm", (start+end)/2, 0, h-housing/2, end-start, pole, housing)
        fin = .02 if housing >= .075 and w >= .5 else 0
        add("light_housing", w*.32, 0, h-(housing+fin)/2, w*.36, d, housing-fin)
        if fin:
            for i in range(4):
                add(f"fin_{i}", w*(.2+.08*i), 0, h-fin/2, min(.04, w*.036), d*.70, fin, steel)
        mats.append({"id": "lens", "color": [.91, .86, .68], "texture": "solid",
                     "roughness": .23, "metallic": 0})
        add("lens", w*.32, 0, h-housing-lens/2, w*.30, d*.84, lens, "lens")
    elif k == "fence":
        t = min(.12, d, w*.2)
        rail = min(.092, h*.18)
        cap = max(.016, min(.04, h*.10))
        spans = max(1, min(6, math.ceil((w-t)/2.15)))
        pitch = (w-t)/spans
        for i in range(spans+1):
            x = (t-w)/2+i*pitch
            add(f"post_{i}", x, 0, (h-cap)/2, t*.86, d*.90, h-cap, steel)
            add(f"post_cap_{i}", x, 0, h-cap/2, t, d, cap, steel)
            if i < spans:
                for j, level in enumerate((.34, .76)):
                    add(f"rail_{i}_{j}", x+pitch/2, 0, h*level, pitch-t*.86, t*.70, rail)
    return validate_recipe({"name": k, "materials": mats, "parts": parts})
