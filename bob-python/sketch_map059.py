"""Show a saved local four-map material on the first surface of a 3D draft."""
from array import array
from math import exp, pi, sqrt
import re

from local_blender059 import current
from material_chat059 import LABELS
from material_jobs import validate
from natural_chat import fold
from pbr_sphere059 import LINEAR
from pbr_verify054 import EMPTY as NO_MAPS, INVALID as BAD_MAPS, READ_ERRORS, read_latest
from sketch_preview059 import EMPTY, INVALID, DIRECTIONS, latest, present
from sketch_renderer059 import _dot, _unit, _KEY, _TILE, render


_COMMAND = re.compile(
    r"(?:pokaz|wyswietl|podejrzyj) (?:mi )?(?:"
    r"(?:ostatni )?szkic 3d z (?:ostatnim )?materialem pbr|"
    r"(?:ostatni )?material pbr na (?:ostatnim )?szkicu 3d)"
    r"(?: z (ukosa|przodu|tylu|lewej|prawej|gory)(?: strony)?)?[.!?]*")
_VIEW = {fold(description[2:]): view for view, description in DIRECTIONS.items()}


def request(text):
    match = _COMMAND.fullmatch(" ".join(fold(text).split()))
    return _VIEW[match[1] or "ukosa"] if match else None


def _encode(index):
    v = index/4096
    if v > .75:
        v = 1-.25*exp(-4*(v-.75))
    return int(.5 + 255*(12.92*v if v <= .0031308 else 1.055*v**(1/2.4)-.055))


# Quantize the final illumination only. The highlights saturate before the last index.
_SRGB = bytes(_encode(i) for i in range(12289))
_LIGHT = _unit(_KEY)


class Surface:
    """A fixed-size set of lighting inputs. The original verified maps can now be released."""
    def __init__(self, kind, n, maps):
        self.kind, self.size = kind, n
        color, normal, roughness, height = maps
        self.tile = tile = array("f")
        step = n//_TILE
        taps = (step//4, step-1-step//4)
        for y in range(_TILE-1, -1, -1):
            for x in range(_TILE):
                r = g = b = 0.0
                nx = ny = nz = rough = high = 0
                for dy in taps:
                    row = y*step+dy
                    for dx in taps:
                        col = x*step+dx
                        i = row*(n*3+1)+1+3*col
                        j = row*(n+1)+1+col
                        r += LINEAR[color[i]]
                        g += LINEAR[color[i+1]]
                        b += LINEAR[color[i+2]]
                        nx += normal[i]
                        ny += normal[i+1]
                        nz += normal[i+2]
                        rough += roughness[j]
                        high += height[j]
                tx, ty, tz = (nx/510-1)*.68, (ny/510-1)*.68, max(.08, nz/510-1)
                inv = 1/sqrt(tx*tx+ty*ty+tz*tz)
                rough = max(.34, rough/1020)
                tile.extend((r/4, g/4, b/4, tx*inv, ty*inv, tz*inv,
                             rough**4, (rough+1)**2/8, .85+.3*high/1020))

    def shader(self, matrix, axis, normal, eye, mirror):
        """Project the lights onto a face's tangent frame once per polygon."""
        tangent = tuple(mirror*row[axis] for row in matrix)
        projection = _dot(tangent, normal)
        u = _unit(tuple(x-projection*y for x, y in zip(tangent, normal)))
        v = (normal[1]*u[2]-normal[2]*u[1], normal[2]*u[0]-normal[0]*u[2],
             normal[0]*u[1]-normal[1]*u[0])
        half = _unit(tuple(x+y for x, y in zip(eye, _LIGHT)))
        lx, ly, lz = (_dot(_LIGHT, d) for d in (u, v, normal))
        hx, hy, hz = (_dot(half, d) for d in (u, v, normal))
        vx, vy, vz = (_dot(eye, d) for d in (u, v, normal))
        metal = .88 if self.kind == "metal" else 0
        fresnel = (1-_dot(eye, half))**5
        f0 = .04*(1-metal)*(1-fresnel)+fresnel
        fm = metal*(1-fresnel)
        ambient = .22+.1*normal[2]+.17*max(0, _dot(normal, (.75, .48, .45)))
        rim = max(0, .12+.15*normal[2])
        tile, lut = self.tile, _SRGB
        # Flat facets reuse texels heavily. Keep at most one 64 KiB cache per face.
        cache = array("I", [0])*(_TILE*_TILE) if max(map(abs, normal)) > .99999 else None

        def pixel(sample):
            if cache is not None and cache[sample]:
                return cache[sample]
            index = sample*9
            tx, ty, tz = tile[index+3], tile[index+4], tile[index+5]
            nl = max(0, lx*tx+ly*ty+lz*tz)
            nh = min(1, max(0, hx*tx+hy*ty+hz*tz))
            nv = min(1, max(.01, vx*tx+vy*ty+vz*tz))
            alpha2, k = tile[index+6], tile[index+7]
            factor = nh*nh*(alpha2-1)+1
            spec = alpha2*nl / (4*pi*factor*factor*(nl*(1-k)+k)*(nv*(1-k)+k))
            fill = ambient*tile[index+8]
            if metal:
                # Broad reflections from the studio ceiling and two soft panels.
                rx = 2*nv*(tx*u[0]+ty*v[0]+tz*normal[0])-eye[0]
                rz = 2*nv*(tx*u[2]+ty*v[2]+tz*normal[2])-eye[2]
                vertical = max(0, 1-3.2*abs(rx+.6))
                overhead = max(0, 1-2.8*abs(rz-.38))
                fill += metal*(.21+.23*(rz+1)+(1-k)*(.72*vertical**2+.40*overhead**2))
            edge = (1-nv)**4*rim
            diffuse = (1-metal)*nl/pi
            red, green, blue = tile[index], tile[index+1], tile[index+2]
            fr, fg, fb = f0+fm*red, f0+fm*green, f0+fm*blue
            r = 3.35*(spec*fr+(1-fr)*diffuse*red)+.79*(fill*red+edge)
            g = 3.1825*(spec*fg+(1-fg)*diffuse*green)+.88*(fill*green+edge)
            b = 2.9815*(spec*fb+(1-fb)*diffuse*blue)+fill*blue+edge
            packed = (1 << 30 | lut[min(12288, int(r*4096+.5))] << 20 |
                      lut[min(12288, int(g*4096+.5))] << 10 | lut[min(12288, int(b*4096+.5))])
            if cache is not None:
                cache[sample] = packed
            return packed

        return pixel


def _surface(db):
    recipe = {}
    saved = read_latest(db, retain=True, recipe_out=recipe)
    if saved is None:
        return None
    n, _, seams, maps = saved
    if seams != 4:
        raise ValueError("Niezgodne brzegi map.")
    return Surface(validate(recipe)["kind"], n, maps)


def preview(chat, view):
    anchor = latest(chat.db)
    if anchor is None:
        return chat.result(EMPTY)
    draft = current(chat, anchor)
    if not draft:
        return chat.result(INVALID)
    try:
        surface = _surface(chat.db)
    except READ_ERRORS:
        return chat.result(BAD_MAPS)
    if surface is None:
        return chat.result(NO_MAPS)
    image = render(draft["recipe"], view, surface)
    answer = (f"Na szkicu {DIRECTIONS[view]} widzisz materiał PBR „{LABELS[surface.kind]}” "
              f"(4 mapy {surface.size} × {surface.size}). Zastępuje pierwszy materiał tylko w podglądzie. "
              "Recepta Blendera pozostaje bez zmian.")
    # Keep a preview-only marker. Offering to render this substitution would misrepresent the recipe.
    return present(chat, answer, {"kind": "sketch_pbr"}, image)
