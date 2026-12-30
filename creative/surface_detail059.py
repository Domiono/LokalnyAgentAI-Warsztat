"""Periodic material details shared by the PNG and Blender jobs.

Coordinates run down the image. MaterialEngine on Android uses the same sampling,
seeded grid and finite differences so an exported recipe retains its appearance.
"""
import math


def _random(seed, count):
    # Fixed 32-bit sequence for textures only. Match Java's integer wraparound.
    state = seed
    values = []
    for _ in range(count):
        state = (state * 1664525 + 1013904223) & 0xffffffff
        values.append((state >> 8) / 16777216)
    return values


class PeriodicNoise:
    def __init__(self, grid, seed, n):
        self.g = grid
        self.v = _random(seed, grid * grid)
        self.coords = []
        for i in range(n):
            pos = i * grid / (n - 1)
            index = int(pos)
            fraction = pos - index
            self.coords.append((index % grid, (index + 1) % grid, fraction ** 2 * (3 - 2 * fraction)))

        self.rows = [(a*grid, b*grid, weight) for a, b, weight in self.coords]

    def at(self, x, y):
        t = self.v
        a, b, u = self.coords[x]
        c, d, v = self.rows[y]
        return ((t[c+a]*(1-u) + t[c+b]*u)*(1-v)
                + (t[d+a]*(1-u) + t[d+b]*u)*v)


KINDS = ("asphalt", "brick", "concrete", "wood", "stone", "metal", "fabric", "sand")


class SurfaceDetail:
    def __init__(self, kind, n, scale, seed, roughness):
        if kind not in KINDS:
            raise ValueError("Unsupported surface")
        self.kind, self.roughness, self.seed = kind, roughness, seed
        self.period = period = n - 1
        self.scale = scale
        self.fractions = [i/period for i in range(period)]
        if kind == "wood":
            # Limit knot calculations to scanlines that can intersect a knot.
            self.knots = []
            for v in self.fractions:
                active = []
                for ku, kv, size in ((.21, .29, 1.0), (.76, .78, .72), (.53, .13, .58)):
                    dy = (v-kv)*8/size
                    if -1 < dy < 1:
                        active.append((ku, size, dy))
                self.knots.append(active)
        self.low, self.mid, self.high = [
            PeriodicNoise(g, seed + i * 7919, n)
            for i, g in enumerate((scale * 2, scale * 7, min(period // 2, scale * 29)))
        ]
        # Keep individual threads and growth lines resolvable even at 256 px.
        self.rings = min(period // 6, 8 * scale)
        self.fibres = min(period // 3, 26 * scale)
        count = min(period // 6, 16 * scale)
        if kind == "fabric":
            self.weave = [math.sin(math.tau * count * i / period) for i in range(period)]
        if kind == "metal":
            self.brush = _random(seed + 15235, period)

    def sample(self, x, y):
        """Return relative height, sRGB tone multiplier and linear roughness."""
        x, y = x % self.period, y % self.period
        u, v = self.fractions[x], self.fractions[y]
        a = self.low.at(x, y) - .5
        b = self.mid.at(x, y) - .5
        c = self.high.at(x, y) - .5
        # A tiny deterministic grain below the finest interpolated noise layer.
        q = (self.seed + x * 83492791 + y * 19349663) & 0xffffffff
        grit = ((((q ^ (q >> 16)) * 73244475) >> 8) & 65535) / 65536 - .5
        rr = self.roughness

        if self.kind == "wood":
            # Growth rings bend and converge around isolated knots.
            warp = .49 * a + .13 * b + .2 * math.sin(math.tau * (2*u + v))
            knots = 0.0
            for ku, size, dy in self.knots[y]:
                dx = (u - ku) * 18 / size
                near = dx*dx + dy*dy
                if near < 1:
                    warp -= 4.5 * dy * math.exp(-near*7)
                    knots += math.exp(-near*42) * (.58 + .14 * math.sin(62 * math.sqrt(near)))
            grain = math.sin(math.tau * (self.rings*v + warp) + 2.8 * math.sin(math.tau * 5 * v + .45*a))
            late = (.5 + .5 * grain)**4
            fibre = math.sin(math.tau * (self.fibres*v + 1.8*warp)) * math.cos(math.tau * (2*u + 3*v))
            z = .53 - .064*late + .033*fibre + .062*c + .035*grit - .12*knots
            t = 1.04 + .14*a + .08*b - (.145 + .12*b)*late + .045*fibre + .05*grit - .65*knots
            return z, t, rr + .065*late + .076*c + .04*grit - .02

        if self.kind == "metal":
            # Thin, aperiodic brushing, mostly in roughness. No regular corrugation.
            brush = self.brush[y] - .5
            z = .5 + .018*b + .018*c + .007*grit + .009*brush
            t = 1 + .042*a + .03*b + .025*c + .022*grit + .045*brush
            return z, t, rr + .045*a + .036*b + .036*grit + .085*brush

        if self.kind == "fabric":
            crossing = self.weave[x] * self.weave[y]
            z = .5 + .115*crossing + .04*c + .024*grit
            t = .97 + .13*crossing + .072*a + .064*c + .06*grit
            return z, t, rr - .044*crossing + .065*b + .04*grit

        if self.kind == "brick":
            rows, cols = self.scale*4, self.scale*2
            ry, row = (v*rows) % 1, int(v*rows) % rows
            rx = (u*cols + (row % 2)*.5) % 1
            j = min(1, min(ry, 1-ry, rx, 1-rx)*24)
            z = .21 + .66*j + .08*(.5*a + .3*b + .2*c)
            t = .37 + .63*j + .15*a
            return z, t, rr + .08*(1-j) - .035*j + .035*c

        if self.kind == "asphalt":
            gran = max(0, min(1, (c+.15)*1.6))
            pebble = .65*gran + .35*(grit+.5)
            z = .32 + .33*pebble + .12*b
            t = .785 + .44*pebble + .17*a + .18*grit
            return z, t, rr + .09*(.5*a + .3*b + .2*c) + .055*grit

        if self.kind == "sand":
            z = .57 + .30*c + .12*b + .045*grit
            t = 1.055 + .25*c + .16*a + .06*grit
            return z, t, rr + .09*c + .055*b

        if self.kind == "concrete":
            z = .575 + .16*b + .09*c + .038*grit
            t = 1.065 + .29*a + .20*c + .048*grit
            return z, t, rr + .10*b + .04*grit

        # Mottled stone. Narrow veins follow a warped field, not the sampling grid.
        cloud = .66*a + .30*b + .17*c
        vein = max(0, 1 - abs(cloud + .04 + .025*grit)*41)
        pore = max(0, -c - .38) * 5
        z = .52 + .1*a + .1*b + .16*c + .075*grit - .055*vein - .125*pore
        t = 1 + .27*cloud + .14*c + .16*grit - .13*vein - .18*pore
        return z, t, rr + .11*c + .09*grit + .06*vein + .10*pore
