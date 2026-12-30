"""Parametric civilian prop templates; the language model chooses dimensions/materials."""
from creative_recipe import validate_recipe, vec, num
KINDS=("bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet")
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
                      "bevel": min(.004, min(size) * .12) if shape == "box" else 0})

    steel = "secondary"
    if k in ("stool", "table", "bench"):
        top = max(.018, min(.052, h * .055))
        seat = h * .52 if k == "bench" else h
        leg = max(.02, min(.07, min(w, d) * .12))
        beam = max(.016, min(.055, h * .06))
        if k == "bench":
            # Both rails sit directly under *all* slats, including the middle one.
            count = max(3, min(5, int(d / .085)))
            gap = min(.009, d / count * .12)
            plank = (d - (count - 1) * gap) / count
            for i in range(count):
                y = -d / 2 + plank / 2 + i * (plank + gap)
                add(f"seat_{i}", 0, y, seat - top / 2, w, plank, top)
            for i, x in enumerate((-w * .37, w * .37)):
                add(f"support_{i}", x, 0, seat - top - beam / 2, leg, d * .94, beam, steel)
                add(f"back_support_{i}", x, (d - leg) / 2, (seat + h) / 2, leg, leg, h - seat, steel)
            thickness = min(.038, d * .18)
            for i in range(2):
                add(f"back_board_{i}", 0, d / 2 - leg - thickness / 2,
                    seat + (.43 + .38 * i) * (h - seat), w, thickness, (h - seat) * .32)
        else:
            add("top", 0, 0, seat - top / 2, w, d, top)
            for i, sign in enumerate((-1, 1)):
                add(f"apron_x_{i}", 0, sign * d * .36, seat - top - beam / 2,
                    w * .74 - leg, leg, beam, steel)
                add(f"apron_y_{i}", sign * w * .37, 0, seat - top - beam / 2,
                    leg, d * .72 - leg, beam, steel)
        foot = seat - top - (beam if k == "bench" else 0)
        for i, x in enumerate((-w * .37, w * .37)):
            for j, y in enumerate((-d * .36, d * .36)):
                add(f"leg_{2 * i + j}", x, y, foot / 2, leg, leg, foot, steel)
    elif k == "crate":
        # Four strips per band wrap the crate instead of passing through its body.
        band = min(.021, min(d, h) * .14)
        strap = max(.018, w * .077)
        add("body", 0, 0, h / 2, w, d - 2 * band, h - 2 * band)
        for i, x in enumerate((-w * .34, w * .34)):
            for j, sign in enumerate((-1, 1)):
                add(f"band_z_{i}_{j}", x, sign * (d - band) / 2, h / 2,
                    strap, band, h - 2 * band, steel)
                add(f"band_y_{i}_{j}", x, 0, h / 2 + sign * (h - band) / 2,
                    strap, d, band, steel)
    elif k == "cabinet":
        door = min(.027, d * .16)
        handle = min(.04, d * .19)
        gap = min(.007, w * .04)
        add("body", 0, (door + handle) / 2, h / 2, w, d - door - handle, h)
        for i, sign in enumerate((-1, 1)):
            add(f"door_{i}", sign * w * .25, -d / 2 + handle + door / 2,
                h / 2, w * .5 - gap, door, h * .96)
            add(f"handle_{i}", sign * min(.055, w * .15), (handle - d) / 2,
                h * .53, min(.024, w * .14), handle, min(.14, h * .15), steel)
    elif k == "planter":
        # Open cavity with a bottom and a separate rim.
        wall = min(.04, min(w, d, h) * .15)
        add("bottom", 0, 0, wall / 2, w, d, wall)
        for i, sign in enumerate((-1, 1)):
            for label, z, height, mat in (("side", h / 2, h - 2 * wall, "primary"),
                                          ("rim", h - wall / 2, wall, steel)):
                add(f"{label}_x_{i}", 0, sign * (d - wall) / 2, z, w, wall, height, mat)
                add(f"{label}_y_{i}", sign * (w - wall) / 2, 0, z, wall, d - 2 * wall, height, mat)
    elif k == "bollard":
        for name, lo, hi, scale, material in (("foot", 0, .13, 1, steel),
                                             ("pole", .13, .70, .69, "primary"),
                                             ("band", .70, .82, .72, steel),
                                             ("cap", .82, 1, .69, "primary")):
            add(name, 0, 0, h * (lo + hi) / 2, w * scale, d * scale, h * (hi - lo),
                material, "cylinder")
    elif k == "streetlamp":
        base = min(d, w * .32)
        pole = max(.016, min(base * .4, .14))
        foot = min(.18, h * .16)
        housing = min(.18, h * .12)
        lens = min(.05, h * .11)
        x = (base - w) / 2
        add("base", x, 0, foot / 2, base, base, foot, steel, "cylinder")
        add("pole", x, 0, (h + foot - housing) / 2, pole, pole, h - foot - housing, steel, "cylinder")
        start, end = x - pole / 2, w * .14
        add("arm", (start + end) / 2, 0, h - housing / 2, end - start, pole, housing, steel)
        add("light_housing", w * .32, 0, h - housing / 2, w * .36, d, housing)
        mats.append({"id": "lens", "color": [.91, .86, .68], "texture": "solid",
                     "roughness": .23, "metallic": 0})
        add("lens", w * .32, 0, h - housing - lens / 2, w * .30, d * .84, lens, "lens")
    elif k == "fence":
        t = min(.12, d, w * .2)
        rail = min(.068, h * .19)
        for i, sign in enumerate((-1, 1)):
            add(f"post_{i}", sign * (w - t) / 2, 0, h / 2, t, d, h, steel)
        for i, z in enumerate((h * .35, h * .8)):
            add(f"rail_{i}", 0, 0, z, w - 2 * t, t, rail)
    return validate_recipe({"name": k, "materials": mats, "parts": parts})
