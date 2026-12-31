package pl.localagent.ai;

import java.io.File;
import java.io.IOException;
import java.io.InterruptedIOException;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;

/** CPU-only material preview. All four scanline buffers come from the selected saved job. */
final class PbrSphere059 {
    static final int SIZE = 320;
    private static final double[] LINEAR = new double[256];
    private static final double[] KEY = {1, .95, .89};
    private static final double[] SKY = {.79, .88, 1};
    private static final Pattern COMMAND = Pattern.compile(
            "(?:pokaz|wyswietl|podejrzyj|zwizualizuj) (?:mi )?(?:ostatni material|material|ostatnia teksture|teksture|ostatnie mapy|mapy)"
                    + "(?: pbr)? na (?:kuli|sferze)(?:(?: ze? swiatlem)? z (lewej|prawej)(?: strony)?)?[.!?]*");

    static {
        for (int i=0; i<LINEAR.length; i++) {
            double v = i/255.0;
            LINEAR[i] = v<=.04045 ? v/12.92 : Math.pow((v+.055)/1.055, 2.4);
        }
    }

    static double linear(byte value) {
        return LINEAR[value&255];
    }

    static final class Preview {
        final String answer, image;
        final boolean reused;
        Preview(String answer,String image){this(answer,image,false);}
        Preview(String answer,String image,boolean reused){this.answer=answer;this.image=image;this.reused=reused;}
    }
    static final class Cache {
        String key;
        final java.util.Map<String,Hit> sides=new java.util.HashMap<>();
        void clear(){key=null;sides.clear();}
    }
    static final class Hit{
        final String image;final int n;
        Hit(String image,int n){this.image=image;this.n=n;}
    }

    static String request(String text) {
        Matcher m = COMMAND.matcher(NaturalChat.fold(text));
        return m.matches() ? (m.group(1)==null ? "lewej" : m.group(1)) : null;
    }

    private static byte encode(double value) {
        double v = Math.max(0, Math.min(1, value));
        double encoded = v<=.0031308 ? 12.92*v : 1.055*Math.pow(v, 1/2.4)-.055;
        return (byte)(int)(255*encoded+.5);
    }

    static byte[] render(PbrVerify054.Material material, String side) throws IOException {
        int n = material.n, period = n-1;
        byte[] color = material.maps[0], normal = material.maps[1];
        byte[] roughness = material.maps[2], height = material.maps[3];
        byte[] out = new byte[SIZE*SIZE*3];
        double radius = SIZE*.395, cx = SIZE*.5, cy = SIZE*.46;
        double lx = -.60, ly = .55;
        if ("prawej".equals(side)) {
            lx = .91;
            ly = .32;
        }
        double lz = Math.sqrt(1-lx*lx-ly*ly);
        double hlen = Math.sqrt(2+2*lz);
        double hx = lx/hlen, hy = ly/hlen, hz = (lz+1)/hlen;
        double fresnel = Math.pow(1-hz, 5);
        double amount = material.metal ? .88 : 0;
        for (int py=0; py<SIZE; py++) {
            if (Thread.interrupted()) throw new InterruptedIOException("Anulowano podgląd.");
            double y = (cy-py-.5)/radius;
            int row = (int)(Math.acos(Math.max(-1, Math.min(1, y)))/Math.PI*period+.5);
            double axis = Math.sqrt(Math.max(.00001, 1-y*y));
            for (int px=0; px<SIZE; px++) {
                double x = (px+.5-cx)/radius, z2 = 1-x*x-y*y;
                int offset = 3*(py*SIZE+px);
                double shade = .055 + .235*py/SIZE;
                if (y<-.56) {
                    shade *= 1-.68*Math.exp(-2.2*(x+lx*.22)*(x+lx*.22) - 48*(y+1.02)*(y+1.02));
                    shade *= 1-.8*Math.exp(-8*x*x - 210*(y+1.005)*(y+1.005));
                }
                if (z2<=0) {
                    out[offset] = encode(shade*.79);
                    out[offset+1] = encode(shade*.88);
                    out[offset+2] = encode(shade);
                    continue;
                }

                double z = Math.sqrt(z2);
                int col = (int)((.5 + Math.atan2(x, z)/Math.PI)*period+.5);
                // One leading PNG filter byte per scanline, already verified zero.
                int i = row*(n*3+1) + 1 + 3*col, j = row*(n+1) + 1 + col;
                double tx = ((normal[i]&255)/127.5-1)*.68;
                double ty = ((normal[i+1]&255)/127.5-1)*.68;
                double tz = Math.max(.08, (normal[i+2]&255)/127.5-1);
                double inv = 1/Math.sqrt(tx*tx + ty*ty + tz*tz);
                double nx = (x*tz + (z*tx - x*y*ty)/axis)*inv;
                double ny = (y*tz + axis*ty)*inv;
                double nz = (z*tz - (x*tx + y*z*ty)/axis)*inv;
                double nl = Math.max(0, nx*lx + ny*ly + nz*lz);
                double nh = Math.min(1, Math.max(0, nx*hx + ny*hy + nz*hz));
                double nv = Math.max(.01, nz);
                // GGX specular lobe with a finite minimum width for this small preview.
                double rough = Math.max(.34, (roughness[j]&255)/255.0);
                double alpha2 = rough*rough*rough*rough;
                double den = nh*nh*(alpha2-1)+1;
                double d = alpha2 / (Math.PI*den*den);
                double k = (rough+1)*(rough+1)/8;
                double spec = d * nl / (4*(nl*(1-k)+k)*(nv*(1-k)+k));
                double ambient = (.195+.12*ny)*(.85+.3*(height[j]&255)/255);
                double rim = Math.pow(1-nv, 4) * (.12+.15*ny);
                double coverage = Math.min(1, z2*radius*.5+.5);
                for (int channel=0; channel<3; channel++) {
                    double base = linear(color[i+channel]);
                    double f0 = .04*(1-amount) + base*amount;
                    double f = f0 + (1-f0)*fresnel;
                    double reflection = spec*f + (1-f)*(1-amount)*base*nl/Math.PI;
                    double value = KEY[channel]*3.35*reflection + SKY[channel]*(base*ambient + rim);
                    value = Math.max(0, value);
                    if (value>.75) value = 1-.25*Math.exp(-4*(value-.75));
                    out[offset+channel] = encode(coverage*value + (1-coverage)*shade*SKY[channel]);
                }
            }
        }
        return MaterialEngine.png(SIZE, out, 3);
    }

    static Preview preview(JSONArray history, File root, File previews, String side){
        return preview(history,root,previews,side,new Cache());
    }
    static Preview preview(JSONArray history, File root, File previews, String side,Cache cache) {
        try {
            if(cache.key!=null&&cache.sides.containsKey(side)){
                String current=PbrVerify054.fingerprintLatest068(history,root,previews);
                if(current==null){cache.clear();return new Preview(PbrVerify054.EMPTY,null);}
                if(!current.equals(cache.key))cache.clear();
                else{
                    Hit hit=cache.sides.get(side);
                    if(hit!=null&&ChatMedia.validName(hit.image)){
                        try{
                            byte[] png=PbrVerify054.read(previews,hit.image,1024*1024);
                            if(hit.image.equals(ArtifactPhoto.sha(png)+".png")){
                                if(Thread.currentThread().isInterrupted())throw new InterruptedIOException();
                                return new Preview(answer(hit.n,side)+" Odtworzyłem podgląd po sprawdzeniu identycznych bajtów.",hit.image,true);
                            }
                        }catch(InterruptedIOException stopped){throw stopped;
                        }catch(IOException unavailable){/* Recompute or hold; never show stale image. */}
                        cache.sides.remove(side);
                    }
                }
            }
        }catch(InterruptedIOException stopped){cache.clear();return new Preview("Anulowano podgląd.",null);
        }catch(Exception e){cache.clear();return new Preview(PbrVerify054.INVALID,null);}
        PbrVerify054.Material material;
        try {
            material = PbrVerify054.readLatest(history, root, previews, true);
            if (material==null){cache.clear();return new Preview(PbrVerify054.EMPTY,null);}
            if (material.seams!=4){cache.clear();return new Preview(PbrVerify054.INVALID,null);}
        }catch(Exception e){cache.clear();return new Preview(PbrVerify054.INVALID,null);}
        try {
            String image = ChatMedia.save(previews,render(material,side));
            String key=PbrVerify054.fingerprintKey068(root,material.id,material.fingerprints);
            if(!key.equals(cache.key)){cache.clear();cache.key=key;}
            if(side.equals("lewej")||side.equals("prawej"))cache.sides.put(side,new Hit(image,material.n));
            return new Preview(answer(material.n,side),image);
        }catch(InterruptedIOException e){return new Preview("Anulowano podgląd.",null);
        }catch(Exception e){return new Preview("Nie zapisałem podglądu materiału.",null);}
    }
    private static String answer(int n,String side){
        return "Podgląd materiału na kuli. Światło z "+side+
               ". Użyłem zapisanych czterech map "+n+" × "+n+" bez ponownego generowania.";
    }
}
