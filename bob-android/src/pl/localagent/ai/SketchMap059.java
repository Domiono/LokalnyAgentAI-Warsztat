package pl.localagent.ai;

import java.io.File;
import java.io.InterruptedIOException;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONObject;

import static pl.localagent.ai.SketchRenderer059.TILE;
import static pl.localagent.ai.SketchRenderer059.dot;
import static pl.localagent.ai.SketchRenderer059.unit;

/** Preview four existing PBR maps on a sketch without changing the saved recipe. */
final class SketchMap059 {
    private static final Pattern COMMAND=Pattern.compile(
            "(?:pokaz|wyswietl|podejrzyj) (?:mi )?(?:"
            +"(?:ostatni )?szkic 3d z (?:ostatnim )?materialem pbr|"
            +"(?:ostatni )?material pbr na (?:ostatnim )?szkicu 3d)"
            +"(?: z (ukosa|przodu|tylu|lewej|prawej|gory)(?: strony)?)?[.!?]*");

    static int request(String text) {
        Matcher match=COMMAND.matcher(NaturalChat.fold(text).replaceAll("\\s+"," "));
        if(!match.matches())return -1;
        if(match.group(1)==null)return 0;
        for(int i=0;i<SketchPreview059.DIRECTIONS.length;i++)
            if(NaturalChat.fold(SketchPreview059.DIRECTIONS[i].substring(2)).equals(match.group(1)))return i;
        return -1;
    }

    /** Fixed lighting inputs. The original scanline arrays need not survive the constructor. */
    static final class Surface {
        final String kind;
        final int size;
        final float[] tile=new float[TILE*TILE*9];

        Surface(PbrVerify054.Material material) throws Exception {
            kind=MaterialProtocol.validate(material.recipe).getString("kind");
            int n=size=material.n;
            byte[] color=material.maps[0],normal=material.maps[1],roughness=material.maps[2],height=material.maps[3];
            int step=n/TILE,dst=0;
            int[] taps={step/4,step-1-step/4};
            for(int y=TILE-1;y>=0;y--) {
                if(Thread.currentThread().isInterrupted())throw new InterruptedIOException();
                for(int x=0;x<TILE;x++) {
                    double r=0,g=0,b=0;
                    int nx=0,ny=0,nz=0,rough=0,high=0;
                    for(int dy:taps) {
                        int row=y*step+dy;
                        for(int dx:taps) {
                            int col=x*step+dx;
                            int i=row*(n*3+1)+1+3*col,j=row*(n+1)+1+col;
                            r+=PbrSphere059.linear(color[i]);
                            g+=PbrSphere059.linear(color[i+1]);
                            b+=PbrSphere059.linear(color[i+2]);
                            nx+=normal[i]&255;ny+=normal[i+1]&255;nz+=normal[i+2]&255;
                            rough+=roughness[j]&255;
                            high+=height[j]&255;
                        }
                    }
                    double tx=(nx/510.0-1)*.68,ty=(ny/510.0-1)*.68,tz=Math.max(.08,nz/510.0-1);
                    double inv=1/Math.sqrt(tx*tx+ty*ty+tz*tz),a=Math.max(.34,rough/1020.0);
                    tile[dst++]=(float)(r/4);tile[dst++]=(float)(g/4);tile[dst++]=(float)(b/4);
                    tile[dst++]=(float)(tx*inv);tile[dst++]=(float)(ty*inv);tile[dst++]=(float)(tz*inv);
                    tile[dst++]=(float)Math.pow(a,4);
                    tile[dst++]=(float)((a+1)*(a+1)/8);
                    tile[dst++]=(float)(.85+.3*high/1020);
                }
            }
        }
    }

    /** Transform lights into tangent space once per face. No per-fragment allocations. */
    static final class Shader {
        private static final int[] SRGB=new int[12289];
        private static final double[] LIGHT=SketchRenderer059.keyDirection(),RIM={.75,.48,.45};
        static {
            for(int i=0;i<SRGB.length;i++) {
                double value=i/4096.0;
                if(value>.75)value=1-.25*Math.exp(-4*(value-.75));
                SRGB[i]=(int)(.5+255*(value<=.0031308?12.92*value:1.055*Math.pow(value,1/2.4)-.055));
            }
        }

        final float[] tile;
        final double lx,ly,lz,hx,hy,hz,vx,vy,vz,metal,f0,fm,ambient,rim;

        final double[] u,v,normal,eye;
        Shader(Surface surface,double[][] matrix,int axis,double[] normal,double[] eye,int mirror) {
            tile=surface.tile;
            this.normal=normal;this.eye=eye;
            double[] tangent={mirror*matrix[0][axis],mirror*matrix[1][axis],mirror*matrix[2][axis]};
            double projection=dot(tangent,normal);
            for(int i=0;i<3;i++)tangent[i]-=projection*normal[i];
            u=unit(tangent);
            v=new double[]{normal[1]*u[2]-normal[2]*u[1],normal[2]*u[0]-normal[0]*u[2],
                    normal[0]*u[1]-normal[1]*u[0]};
            double[] half=unit(eye[0]+LIGHT[0],eye[1]+LIGHT[1],eye[2]+LIGHT[2]);
            lx=dot(LIGHT,u);ly=dot(LIGHT,v);lz=dot(LIGHT,normal);
            hx=dot(half,u);hy=dot(half,v);hz=dot(half,normal);
            vx=dot(eye,u);vy=dot(eye,v);vz=dot(eye,normal);
            metal=surface.kind.equals("metal")?.88:0;
            double fresnel=Math.pow(1-dot(eye,half),5);
            f0=.04*(1-metal)*(1-fresnel)+fresnel;
            fm=metal*(1-fresnel);
            ambient=.22+.1*normal[2]+.17*Math.max(0,dot(normal,RIM));
            rim=Math.max(0,.12+.15*normal[2]);
        }

        int pixel(int sample) {
            int i=sample*9;
            double tx=tile[i+3],ty=tile[i+4],tz=tile[i+5];
            double nl=Math.max(0,lx*tx+ly*ty+lz*tz);
            double nh=Math.min(1,Math.max(0,hx*tx+hy*ty+hz*tz));
            double nv=Math.min(1,Math.max(.01,vx*tx+vy*ty+vz*tz));
            double alpha2=tile[i+6],k=tile[i+7],factor=nh*nh*(alpha2-1)+1;
            double spec=alpha2*nl/(4*Math.PI*factor*factor*(nl*(1-k)+k)*(nv*(1-k)+k));
            double fill=ambient*tile[i+8],angle=1-nv,edge=angle*angle*angle*angle*rim;
            if(metal!=0) {
                // Broad reflections from the studio ceiling and two soft panels.
                double rx=2*nv*(tx*u[0]+ty*v[0]+tz*normal[0])-eye[0];
                double rz=2*nv*(tx*u[2]+ty*v[2]+tz*normal[2])-eye[2];
                double vertical=Math.max(0,1-3.2*Math.abs(rx+.6));
                double overhead=Math.max(0,1-2.8*Math.abs(rz-.38));
                fill+=metal*(.21+.23*(rz+1)+(1-k)*(.72*vertical*vertical+.40*overhead*overhead));
            }
            double diffuse=(1-metal)*nl/Math.PI;
            double red=tile[i],green=tile[i+1],blue=tile[i+2];
            double fr=f0+fm*red,fg=f0+fm*green,fb=f0+fm*blue;
            double r=3.35*(spec*fr+(1-fr)*diffuse*red)+.79*(fill*red+edge);
            double g=3.1825*(spec*fg+(1-fg)*diffuse*green)+.88*(fill*green+edge);
            double b=2.9815*(spec*fb+(1-fb)*diffuse*blue)+fill*blue+edge;
            return 1<<30|SRGB[Math.min(12288,(int)(r*4096+.5))]<<20
                    |SRGB[Math.min(12288,(int)(g*4096+.5))]<<10|SRGB[Math.min(12288,(int)(b*4096+.5))];
        }
    }

    private static Surface surface(JSONArray history,File root,File previews) throws Exception {
        PbrVerify054.Material material=PbrVerify054.readLatest(history,root,previews,true);
        if(material==null)return null;
        if(material.seams!=4)throw new IllegalArgumentException();
        return new Surface(material);
    }

    static SketchPreview059.Result preview(JSONArray history,File root,File previews,int view) {
        JSONObject anchor=SketchPreview059.latest(history);
        if(anchor==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
        String error=SketchPreview059.INVALID;
        try {
            JSONObject recipe=CreativeProtocol.validate(anchor.getJSONObject("recipe"));
            error=PbrVerify054.INVALID;
            Surface surface=surface(history,root,previews);
            if(surface==null)return new SketchPreview059.Result(PbrVerify054.EMPTY,null,null);
            error=SketchPreview059.INVALID;
            byte[] png=SketchRenderer059.render(recipe,SketchPreview059.VIEWS[view],surface);
            String filename=ChatMedia.save(previews,png);
            String answer="Na szkicu "+SketchPreview059.DIRECTIONS[view]+" widzisz materiał PBR „"
                    +MaterialChat059.label(surface.kind)+"” (4 mapy "+surface.size+" × "+surface.size
                    +"). Zastępuje pierwszy materiał tylko w podglądzie. Recepta Blendera pozostaje bez zmian.";
            // A preview-only marker prevents offering a Blender render of an unsaved substitution.
            return new SketchPreview059.Result(answer,filename,new JSONObject().put("kind","sketch_pbr"));
        }catch(InterruptedIOException stopped) {
            return new SketchPreview059.Result("Anulowano szkic.",null,null);
        }catch(Exception invalid) {
            return new SketchPreview059.Result(error,null,null);
        }
    }
}
