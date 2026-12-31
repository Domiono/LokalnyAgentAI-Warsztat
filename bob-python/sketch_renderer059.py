"""Small orthographic preview of a validated Blender draft. No engine, mesh import or network."""
from array import array
from functools import lru_cache
import itertools
from math import ceil, cos, exp, floor, pi, radians, sin, sqrt

from creative_recipe import validate_recipe
from material_jobs import png_bytes
from surface_detail059 import SurfaceDetail

SIZE = 320
_TILE = 128
# right, up and toward the viewer. The default angle matches the product studio.
_PERIOD = {"wood": (1.7, .36), "stone": (.72, .72), "metal": (.55, .4),
           "fabric": (.36, .36), "solid": (1, 1), "brick": (1.56, 1.56),
           "asphalt": (.65, .65), "concrete": (.95, .95), "sand": (.52, .52)}
_EYE = (1.45, -2.25, 1.15)
_KEY = (-.53, -.55, .65)


def _dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def _unit(a):
    s = sqrt(_dot(a, a))
    return (a[0]/s, a[1]/s, a[2]/s)


def _camera(view):
    direction = {"front": (0, -1, 0), "back": (0, 1, 0), "left": (-1, 0, 0),
                 "right": (1, 0, 0), "top": (0, 0, 1), "studio": _EYE}[view]
    x, y, z = _unit(direction)
    u, v, _ = _unit((-y, x, 0)) if x or y else (1, 0, 0)
    return (u, v, 0), (-z*v, z*u, x*v-y*u), (x, y, z)


def _rotation(rotation):
    # Blender XYZ Euler angles, expressed as the three rows of Rz Ry Rx.
    x, y, z = map(radians, rotation)
    a, b, c = cos(x), cos(y), cos(z)
    p, q, r = sin(x), sin(y), sin(z)
    return ((b*c, p*q*c-a*r, a*q*c+p*r), (b*r, p*q*r+a*c, a*q*r-p*c), (-q, p*b, a*b))


def _bound(part, rotation, half, direction):
    """Support of a rotated primitive. A tilted sphere rests on its surface, not a box corner."""
    shape, bevel = part["shape"], part["bevel"]
    x, y, z = (_dot(axis, direction) for axis in zip(*rotation))
    w, d, h = half
    if shape == "box":
        return (abs(x)*(w-bevel) + abs(y)*(d-bevel) + abs(z)*(h-bevel)
                + max(abs(x), abs(y), abs(z))*bevel)
    radius = sqrt((w*x)**2 + (d*y)**2)
    if shape == "sphere":
        return sqrt(radius**2+(h*z)**2)
    if shape == "torus":
        return .75*radius + sqrt((.25*radius)**2+(h*z)**2)
    if shape == "cone":
        return max(h*z, radius-h*z)
    return max(radius+abs(z)*(h-bevel), radius*(1-bevel/min(w, d))+abs(z)*h)


def _limits(part, rotation, half, direction):
    center = _dot(part["position"], direction)
    hi = _bound(part, rotation, half, direction)
    lo = _bound(part, rotation, half, [-x for x in direction]) if part["shape"] == "cone" else hi
    return center-lo, center+hi


def _world(matrix, position, point):
    return tuple(_dot(row, point)+value for row, value in zip(matrix, position))


def _box(half, bevel):
    inside = [h-bevel for h in half]
    signs = ((-1, -1), (-1, 1), (1, 1), (1, -1))
    for k in range(3):
        i, j = (k+1)%3, (k+2)%3
        for sign in (-1, 1):
            normal = [0, 0, 0]
            normal[k] = sign
            face = []
            for a, b in signs:
                point = [0, 0, 0]
                point[k], point[i], point[j] = sign*half[k], a*inside[i], b*inside[j]
                face.append(point)
            yield normal, face
        if not bevel:
            continue
        for a, b in signs:
            normal = [0, 0, 0]
            normal[i], normal[j] = a, b
            face = []
            for end, outer in signs:
                point = [0, 0, 0]
                point[k] = end*inside[k]
                point[i] = a*(half[i] if outer > 0 else inside[i])
                point[j] = b*(inside[j] if outer > 0 else half[j])
                face.append(point)
            yield _unit(normal), face
    if bevel:
        for normal in itertools.product((-1, 1), repeat=3):
            face = []
            for k in range(3):
                face.append([s*(half[i] if k == i else inside[i]) for i, s in enumerate(normal)])
            yield _unit(normal), face


def _faces(shape, half, bevel):
    if shape == "box":
        yield from _box(half, bevel)
        return
    w, d, h = half
    if shape == "sphere":
        rings = [(cos(t), sin(t)) for t in (i*pi/12 for i in range(-6, 7))]
    elif shape == "torus":
        rings = [(.75+.25*cos(t), sin(t)) for t in (i*pi/6 for i in range(13))]
    elif shape == "cone":
        rings = [(1, -1), (0, 1)]
    else:
        edge = bevel/min(w, d)
        rings = ([(1-edge, -1), (1, -1+bevel/h), (1, 1-bevel/h), (1-edge, 1)]
                 if bevel else [(1, -1), (1, 1)])

    def point(t, radius, level):
        return w*radius*cos(t), d*radius*sin(t), h*level

    for j in range(24):
        t, end = j*pi/12, (j+1)*pi/12
        if shape in ("cylinder", "cone"):
            for radius, level in (rings[0], rings[-1]):
                if radius:
                    yield (0, 0, level), [(0, 0, h*level), point(t, radius, level), point(end, radius, level)]
        for (r, z), (r2, z2) in zip(rings, rings[1:]):
            middle = (t+end)*.5
            normal = _unit(((z2-z)*cos(middle)/w, (z2-z)*sin(middle)/d, (r-r2)/h))
            yield normal, [point(t, r, z), point(end, r, z), point(end, r2, z2), point(t, r2, z2)]


@lru_cache(maxsize=5)
def _tones(kind):
    if kind == "solid":
        return bytes([128])*(_TILE*_TILE)
    surface = SurfaceDetail(kind, _TILE+1, 3, 1234, .5)
    gain = .42 if kind == "fabric" else .85
    return bytes(max(0, min(255, int((1+gain*(surface.sample(x, _TILE-1-y)[1]-1))*128+.5)))
                 for y in range(_TILE) for x in range(_TILE))


def _shade(material, normal, view):
    key = max(0, _dot(normal, _KEY))
    rim = max(0, _dot(normal, (.75, .48, .45)))
    half = _unit(tuple(x+y for x, y in zip(view, _KEY)))
    metal, rough = material["metallic"], material["roughness"]
    diffuse = (.22 + .1*normal[2] + .92*key + .17*rim)*(1-.70*metal)
    shine = (.035+.38*metal)*max(0, _dot(normal, half))**(4+45*(1-rough))
    shine += (.017+.08*metal)*(1-max(0, _dot(normal, view)))**3

    def encode(v):
        if v > .75:
            v = 1-.25*exp(-4*(v-.75))
        return int(.5 + 255*(12.92*v if v <= .0031308 else 1.055*v**(1/2.4)-.055))

    return tuple(encode(a*diffuse+shine) for a in material["color"])


def _spans(a, b, c, size):
    # Half-open spans through pixel centres give shared edges to exactly one triangle.
    a, b, c = sorted((a, b, c), key=lambda point: point[1])
    if c[1] <= a[1]:
        return
    slope = (c[0]-a[0])/(c[1]-a[1])
    for u, v in ((a, b), (b, c)):
        if u[1] >= v[1]:
            continue
        step = (v[0]-u[0])/(v[1]-u[1])
        for y in range(max(0, ceil(u[1]-.5)), min(size, ceil(v[1]-.5))):
            start = ceil(a[0]+slope*(y+.5-a[1])-.5)
            stop = ceil(u[0]+step*(y+.5-u[1])-.5)
            if start > stop:
                start, stop = stop, start
            if stop > 0 and start < size and stop > start:
                yield y, max(0, start), min(size, stop)


def _fill(a, b, c, size, colors, depth, texture, lit, shader):
    bx, by, cx, cy = b[0]-a[0], b[1]-a[1], c[0]-a[0], c[1]-a[1]
    det = bx*cy-cx*by
    if abs(det) < 1e-8:
        return

    def gradient(i):
        p, q = b[i]-a[i], c[i]-a[i]
        return (p*cy-q*by)/det, (q*bx-p*cx)/det

    zx, zy = gradient(2)
    ux, uy = gradient(3)
    vx, vy = gradient(4)
    red, green, blue = lit
    mask = _TILE-1
    for y, start, stop in _spans(a, b, c, size):
        x0, y0 = start+.5-a[0], y+.5-a[1]
        z = a[2]+zx*x0+zy*y0
        u = a[3]+ux*x0+uy*y0
        v = a[4]+vx*x0+vy*y0
        for index in range(y*size+start, y*size+stop):
            if z > depth[index]:
                depth[index] = z
                sample = (floor(v) & mask)*_TILE+(floor(u) & mask)
                if shader is not None:
                    colors[index] = shader(sample)
                else:
                    tone = texture[sample]
                    # Four samples fit in each ten-bit slot without carrying across channels.
                    colors[index] = (1 << 30 | min(255, red*tone >> 7) << 20
                                     | min(255, green*tone >> 7) << 10 | min(255, blue*tone >> 7))
            z += zx
            u += ux
            v += vx


def _finish(colors, shadow, aa, depth, scale):
    n, pitch = SIZE*aa, SIZE+1
    # A summed-area table softens the ground shadow without extra full-size images.
    total = array("I", [0])*(pitch*pitch)
    for y in range(SIZE):
        row = 0
        for x in range(SIZE):
            row += shadow[y*SIZE+x]
            i = y*pitch+x+1
            total[i+pitch] = row + total[i]
    out = bytearray(SIZE*SIZE*3)
    offsets = tuple(aa*(n*y+x) for x, y in ((-3, 0), (3, 0), (0, -3), (0, 3),
                                                (-2, -2), (-2, 2), (2, -2), (2, 2)))
    for y in range(SIZE):
        top = max(0, y-9)*pitch
        bottom = min(SIZE, y+10)*pitch
        grey = int(124+93*(1-(1-y/SIZE)**2))
        for x in range(SIZE):
            left, right = max(0, x-9), min(SIZE, x+10)
            covered = total[bottom+right]-total[bottom+left]-total[top+right]+total[top+left]
            base = grey - (47*covered // 361)
            sky = (base-8 << 20) | (base << 10) | (base+10)
            i = (y*n+x)*aa
            if aa == 1:
                value = (colors[i] or sky)*4
            else:
                value = ((colors[i] or sky) + (colors[i+1] or sky)
                         + (colors[i+n] or sky) + (colors[i+n+1] or sky))
            red, green, blue = value >> 22 & 255, value >> 12 & 255, value >> 2 & 255
            if colors[i]:
                # Small contact shadows are bounded in screen space. Ignore
                # foreground objects too far from the surface to occlude it.
                dark = 0
                near = depth[i]
                for step in offsets:
                    delta = (depth[i+step]-near)*scale
                    if 3 < delta < 28:
                        dark += 9
                light = 256-dark
                red, green, blue = red*light >> 8, green*light >> 8, blue*light >> 8
            offset = 3*(y*SIZE+x)
            out[offset], out[offset+1], out[offset+2] = red, green, blue

    return png_bytes(SIZE, SIZE, out, 3)


def render(recipe, view="studio", surface=None):
    checked = validate_recipe(recipe)
    right, up, eye = _camera(view)
    materials = {m["id"]: m for m in checked["materials"]}
    parts, frame = [], []
    for part in checked["parts"]:
        half = [value/2 for value in part["size"]]
        rotation = _rotation(part["rotation"])
        position = part["position"]
        x = _limits(part, rotation, half, right)
        y = _limits(part, rotation, half, tuple(-t for t in up))
        z = _limits(part, rotation, half, (0, 0, 1))
        frame.extend(zip(x, y, z))
        parts.append((part, half, rotation, position, (x[1]-x[0])*(y[1]-y[0])))

    xs, ys, zs = zip(*frame)
    center_x, center_y = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    ground = min(zs)
    scale = .86*SIZE/max(max(xs)-min(xs), max(ys)-min(ys))
    # Adapt to many overlapping parts while keeping the output and memory bounds fixed.
    aa = 1 if scale*scale*sum(p[4] for p in parts) > 5*SIZE*SIZE else 2
    n = SIZE*aa
    colors = array("I", [0])*(n*n)
    depth = array("d", [-float("inf")])*(n*n)
    shadow = bytearray(SIZE*SIZE)
    ox, oy = SIZE*.5-center_x*scale, SIZE*.478-center_y*scale

    for variant, (part, half, rotation, position, _) in enumerate(parts):
        variant=part.get("uv_phase_index",variant)
        material = materials[part["material"]]
        mapped = surface if material is checked["materials"][0] else None
        kind = mapped.kind if mapped else material["texture"]
        texture = None if mapped else _tones(kind)
        period_u, period_v = _PERIOD[kind]
        align = kind == "brick" and not any(part["rotation"])
        for normal, face in _faces(part["shape"], half, part["bevel"]):
            unit = tuple(_dot(row, normal) for row in rotation)
            points = [_world(rotation, position, p) for p in face]
            if eye[2] > 0 and _dot(unit, (-.19, -.11, 1)) > 1e-6:
                projected = []
                for x, y, z in points:
                    foot = (x+.19*(z-ground), y+.11*(z-ground), ground)
                    projected.append((ox+scale*_dot(right, foot), oy-scale*_dot(up, foot)))
                for j in range(2, len(face)):
                    for y, left, end in _spans(projected[0], projected[j-1], projected[j], SIZE):
                        shadow[y*SIZE+left:y*SIZE+end] = b"\1"*(end-left)
            if _dot(unit, eye) < 1e-7:
                continue
            lit = (0, 0, 0) if mapped else _shade(material, unit, eye)
            dominant = max(range(3), key=lambda i: abs(normal[i]))
            u, v = sorted((i for i in range(3) if i != dominant), key=lambda i: -half[i])
            if align and u > v:
                u, v = v, u
            flip = (1 if (u+1)%3 == v else -1)*(1 if normal[dominant] > 0 else -1)
            shader = mapped.shader(rotation, u, unit, eye, flip if align else 1) if mapped else None
            # Keep rows of masonry continuous across adjacent template panels.
            vertices = [((ox+scale*_dot(right, p))*aa, (oy-scale*_dot(up, p))*aa,
                         _dot(eye, p), _TILE*(flip*p[u]/period_u if align else raw[u]/period_u+variant*.382),
                         _TILE*(p[v]/period_v if align else flip*raw[v]/period_v+variant*.618))
                        for p, raw in zip(points, face)]
            for j in range(2, len(face)):
                _fill(vertices[0], vertices[j-1], vertices[j], n, colors, depth, texture, lit, shader)
    return _finish(colors, shadow, aa, depth, scale)
