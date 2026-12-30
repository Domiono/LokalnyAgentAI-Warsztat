package pl.localagent.ai;

/** Matches surface_detail059.py. One mutable sampler per job, no per-pixel objects. */
final class SurfaceDetail059 {
    private static final double TAU = 2 * Math.PI;
    private static final double[][] KNOTS = {{.21, .29, 1.0}, {.76, .78, .72}, {.53, .13, .58}};
    private final String kind;
    private final int period, rings, fibres, seed, scale;
    private final double baseRoughness;
    private final double[] weave, brush;
    private final Noise low, mid, high;
    double height, tone, roughness;

    private static final class Noise {
        final int grid;
        final double[] values, frac;
        final int[] first, next;

        Noise(int grid, int seed, int n) {
            this.grid = grid;
            values = randomGrid(seed, grid*grid);
            frac = new double[n];
            first = new int[n];
            next = new int[n];
            for (int i = 0; i < n; i++) {
                double position = (double)i*grid/(n-1);
                int p = (int)position;
                double f = position - p;
                first[i] = p%grid;
                next[i] = (p+1)%grid;
                frac[i] = f*f*(3-2*f);
            }
        }

        double at(int x, int y) {
            double u = frac[x], v = frac[y];
            int a = first[x], b = next[x], c = first[y], d = next[y];
            return (values[c*grid+a]*(1-u) + values[c*grid+b]*u)*(1-v)
                    + (values[d*grid+a]*(1-u) + values[d*grid+b]*u)*v;
        }
    }

    private static double[] randomGrid(int state, int count) {
        double[] values = new double[count];
        for (int i = 0; i < count; i++) {
            state = state * 1664525 + 1013904223;
            values[i] = (state >>> 8) / 16777216.0;
        }
        return values;
    }

    SurfaceDetail059(String kind, int n, int scale, int seed, double roughness) {
        this.scale = scale;
        this.kind = kind;
        this.baseRoughness = roughness;
        this.seed = seed;
        period = n-1;
        low = new Noise(scale*2, seed, n);
        mid = new Noise(scale*7, seed+7919, n);
        high = new Noise(Math.min(period/2, scale*29), seed+15838, n);
        rings = Math.min(period/6, 8*scale);
        fibres = Math.min(period/3, 26*scale);
        int count = Math.min(period/6, 16*scale);
        weave = new double["fabric".equals(kind) ? period : 0];
        for (int i = 0; i < weave.length; i++) weave[i] = Math.sin(TAU*count*i/period);
        brush = randomGrid(seed+15235, "metal".equals(kind) ? period : 0);
    }

    void sample(int x, int y) {
        x %= period;
        y %= period;
        double u = (double)x/period, v = (double)y/period;
        double a = low.at(x,y)-.5, b = mid.at(x,y)-.5, c = high.at(x,y)-.5;
        int q = seed + x*83492791 + y*19349663;
        double grit = ((((q ^ (q >>> 16))*73244475) >>> 8) & 65535) / 65536.0 - .5;

        switch (kind) {
            case "wood":
                double warp = .49*a + .13*b + .2*Math.sin(TAU*(2*u+v));
                double knots = 0;
                for (double[] knot : KNOTS) {
                    double dx = (u-knot[0])*18/knot[2], dy = (v-knot[1])*8/knot[2];
                    double near = dx*dx + dy*dy;
                    if (near < 1) {
                        warp -= 4.5*dy*Math.exp(-near*7);
                        knots += Math.exp(-near*42)*(.58 + .14*Math.sin(62*Math.sqrt(near)));
                    }
                }
                double grain = Math.sin(TAU*(rings*v+warp) + 2.8*Math.sin(TAU*5*v + .45*a));
                double late = Math.pow(.5 + .5*grain, 4);
                double fibre = Math.sin(TAU*(fibres*v+1.8*warp))*Math.cos(TAU*(2*u+3*v));
                height = .53 - .064*late + .033*fibre + .062*c + .035*grit - .12*knots;
                tone = 1.04 + .14*a + .08*b - (.145 + .12*b)*late + .045*fibre + .05*grit - .65*knots;
                roughness = baseRoughness + .065*late + .076*c + .04*grit - .02;
                break;
            case "metal":
                double stroke = brush[y] - .5;
                height = .5 + .018*b + .018*c + .007*grit + .009*stroke;
                tone = 1 + .042*a + .03*b + .025*c + .022*grit + .045*stroke;
                roughness = baseRoughness + .045*a + .036*b + .036*grit + .085*stroke;
                break;
            case "fabric":
                double crossing = weave[x] * weave[y];
                height = .5 + .115*crossing + .04*c + .024*grit;
                tone = .97 + .13*crossing + .072*a + .064*c + .06*grit;
                roughness = baseRoughness - .044*crossing + .065*b + .04*grit;
                break;
            case "brick":
                int rows = scale*4, cols = scale*2;
                double ry = v*rows - Math.floor(v*rows);
                int row = ((int)(v*rows))%rows;
                double xx = u*cols + (row%2)*.5, rx = xx - Math.floor(xx);
                double j = Math.min(1, Math.min(Math.min(ry,1-ry),Math.min(rx,1-rx))*24);
                height = .21 + .66*j + .08*(.5*a + .3*b + .2*c);
                tone = .37 + .63*j + .15*a;
                roughness = baseRoughness + .08*(1-j) - .035*j + .035*c;
                break;
            case "asphalt":
                double gran = Math.max(0, Math.min(1, (c+.15)*1.6));
                double pebble = .65*gran + .35*(grit+.5);
                height = .32 + .33*pebble + .12*b;
                tone = .785 + .44*pebble + .17*a + .18*grit;
                roughness = baseRoughness + .09*(.5*a + .3*b + .2*c) + .055*grit;
                break;
            case "sand":
                height = .57 + .30*c + .12*b + .045*grit;
                tone = 1.055 + .25*c + .16*a + .06*grit;
                roughness = baseRoughness + .09*c + .055*b;
                break;
            case "concrete":
                height = .575 + .16*b + .09*c + .038*grit;
                tone = 1.065 + .29*a + .20*c + .048*grit;
                roughness = baseRoughness + .10*b + .04*grit;
                break;
            case "stone":
                double cloud = .66*a + .30*b + .17*c;
                double vein = Math.max(0, 1 - Math.abs(cloud + .04 + .025*grit)*41);
                double pore = Math.max(0, -c - .38)*5;
                height = .52 + .1*a + .1*b + .16*c + .075*grit - .055*vein - .125*pore;
                tone = 1 + .27*cloud + .14*c + .16*grit - .13*vein - .18*pore;
                roughness = baseRoughness + .11*c + .09*grit + .06*vein + .10*pore;
                break;
            default:
                throw new IllegalArgumentException("Unsupported surface");
        }
    }
}
