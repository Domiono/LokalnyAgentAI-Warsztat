"""Small offline material preview from the four saved maps, not a new generation."""
import math
import re
import hashlib

from material_jobs import png_bytes
from natural_chat import fold
from pbr_verify054 import EMPTY, INVALID, READ_ERRORS, latest_blobs068, _archive

SIZE = 320
LINEAR = tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in (i/255 for i in range(256)))
_KEY = (1, .95, .89)
_SKY = (.79, .88, 1)
COMMAND = re.compile(
    r"(?:pokaz|wyswietl|podejrzyj|zwizualizuj) (?:mi )?(?:ostatni material|material|ostatnia teksture|teksture|ostatnie mapy|mapy)"
    r"(?: pbr)? na (?:kuli|sferze)(?:(?: ze? swiatlem)? z (lewej|prawej)(?: strony)?)?[.!?]*"
)


def request(text):
    match = COMMAND.fullmatch(fold(text))
    if match:
        return match[1] or "lewej"
    return None


def _byte(value):
    v = max(0, min(1, value))
    encoded = 12.92*v if v <= .0031308 else 1.055*v**(1/2.4) - .055
    return int(255*encoded+.5)


def render(n, metal, maps, side):
    """Orthographic sphere with tangent normals, GGX highlight and a soft ground shadow."""
    color, normal, roughness, height = maps
    out = bytearray(SIZE*SIZE*3)
    radius = SIZE*.395
    cx, cy = SIZE*.5, SIZE*.46
    lx, ly, lz = (-.6, .55, math.sqrt(1-.6**2-.55**2))
    if side == "prawej":
        lx, ly, lz = (.91, .32, math.sqrt(1-.91**2-.32**2))
    hlen = math.sqrt(2+2*lz)
    hx, hy, hz = lx/hlen, ly/hlen, (lz+1)/hlen
    fresnel = (1-hz)**5
    amount = .88 if metal else 0
    period = n-1
    for py in range(SIZE):
        y = (cy-py-.5)/radius
        row = int(math.acos(max(-1, min(1, y)))/math.pi*period+.5)
        axis = math.sqrt(max(.00001, 1-y*y))
        for px in range(SIZE):
            x = (px+.5-cx)/radius
            z2 = 1-x*x-y*y
            offset = 3*(py*SIZE+px)
            shade = .055 + .235*py/SIZE
            if y < -.56:
                shade *= 1 - .68*math.exp(-2.2*(x+lx*.22)**2 - 48*(y+1.02)**2)
                shade *= 1 - .8*math.exp(-8*x*x - 210*(y+1.005)**2)
            if z2 <= 0:
                out[offset] = _byte(shade*.79)
                out[offset+1] = _byte(shade*.88)
                out[offset+2] = _byte(shade)
                continue

            z = math.sqrt(z2)
            col = int((.5 + math.atan2(x, z)/math.pi)*period+.5)
            # Each canonical map has a zero-filter byte at the start of its row.
            i = row*(n*3+1) + 1 + 3*col
            j = row*(n+1) + 1 + col
            tx = (normal[i]/127.5-1)*.68
            ty = (normal[i+1]/127.5-1)*.68
            tz = max(.08, normal[i+2]/127.5-1)
            inv = 1/math.sqrt(tx*tx + ty*ty + tz*tz)
            nx = (x*tz + (z*tx - x*y*ty)/axis)*inv
            ny = (y*tz + axis*ty)*inv
            nz = (z*tz - (x*tx + y*z*ty)/axis)*inv
            nl = max(0, nx*lx + ny*ly + nz*lz)
            nh = min(1, max(0, nx*hx + ny*hy + nz*hz))
            nv = max(.01, nz)
            rough = max(.34, roughness[j]/255)
            alpha2 = rough**4
            d = alpha2 / (math.pi*(nh*nh*(alpha2-1)+1)**2)
            k = (rough+1)**2/8
            spec = d * nl / (4*(nl*(1-k)+k)*(nv*(1-k)+k))
            ambient = (.195+.12*ny)*(.85+.3*height[j]/255)
            rim = (1-nv)**4 * (.12+.15*ny)
            coverage = min(1, z2*radius*.5+.5)
            for channel in range(3):
                base = LINEAR[color[i+channel]]
                f0 = .04*(1-amount) + base*amount
                f = f0 + (1-f0)*fresnel
                reflection = spec*f + (1-f)*(1-amount)*base*nl/math.pi
                value = _KEY[channel]*3.35*reflection + _SKY[channel]*(base*ambient + rim)
                value = max(0, value)
                if value > .75:
                    value = 1 - .25*math.exp(-4*(value-.75))
                out[offset+channel] = _byte(coverage*value + (1-coverage)*shade*_SKY[channel])
    return png_bytes(SIZE, SIZE, out, 3)


def preview(chat, side):
    reused=False
    try:
        blobs=latest_blobs068(chat.db)
        if blobs is None:
            chat._sphere_cache068=None
            return chat.result(EMPTY)
        mid,source_preview,archive=blobs
        # Exact byte identity, not mtime or a path-only cache. Current source
        # is reselected through the original context-reset/history rules.
        key=(chat.project_key(),mid,hashlib.sha256(source_preview).digest(),hashlib.sha256(archive).digest())
        cache=getattr(chat,"_sphere_cache068",None)
        if not cache or cache[0]!=key:
            cache=(key,{})
            chat._sphere_cache068=cache
        hit=cache[1].get(side)
        if hit:
            n,source_id,expected=hit
            row=chat.db.execute("SELECT png FROM chat_media WHERE message_id=? AND length(png) BETWEEN 1 AND 1048576",(source_id,)).fetchone()
            if row and isinstance(row[0],bytes) and hashlib.sha256(row[0]).digest()==expected:
                reused=True
            else:
                cache[1].pop(side,None)
        if not reused:
            n,metal,seams,maps=_archive(archive,source_preview,True)
            if seams!=4:return chat.result(INVALID)
            image=render(n,metal,maps,side)
    except READ_ERRORS:
        chat._sphere_cache068=None
        return chat.result(INVALID)
    answer=(f"Podgląd materiału na kuli. Światło z {side}. "
            f"Użyłem zapisanych czterech map {n} × {n} bez ponownego generowania.")
    if reused:
        answer+=" Odtworzyłem podgląd po sprawdzeniu identycznych bajtów."
        chat.add("assistant",answer,media_ref=source_id)
    else:
        source_id=chat.add("assistant",answer,image)
        if side in ("lewej","prawej"):cache[1][side]=(n,source_id,hashlib.sha256(image).digest())
    return {"answer":answer,"history":chat.history(),"proposals":chat.s.proposals()}
