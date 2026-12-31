package pl.localagent.ai;

import java.io.IOException;
import java.io.InterruptedIOException;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONObject;

/** CPU-only orthographic sketch of a validated Blender recipe. No execution or mesh imports. */
final class SketchRenderer059 {
    static final int SIZE=320;
    static final int TILE=128;
    private static final double[] KEY={-.53,-.55,.65}, RIM={.75,.48,.45}, CAST={-.19,-.11,1};
    private static final int[][] SIGNS={{-1,-1},{-1,1},{1,1},{1,-1}};
    // Only the five texture names accepted by CreativeProtocol. No prompts or recipe data.
    private static final Map<String,byte[]> TONES=new HashMap<>();
    private final double[] eye,right,up,highlight;
    private final int aa,side;
    private final int[] colors;
    private final double[] depth;
    private final byte[] shadow=new byte[SIZE*SIZE];
    private final double scale,ox,oy,ground;

    private static void checkInterrupted() throws InterruptedIOException {
        if(Thread.currentThread().isInterrupted())throw new InterruptedIOException("Anulowano szkic.");
    }

    static double dot(double[] a,double[] b) {
        return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
    }

    static double[] unit(double... a) {
        double s=Math.sqrt(dot(a,a));
        return new double[]{a[0]/s,a[1]/s,a[2]/s};
    }

    static double[] keyDirection() {
        return unit(KEY);
    }

    static double[][] rotation(JSONArray angles) throws Exception {
        double x=Math.toRadians(angles.getDouble(0)),y=Math.toRadians(angles.getDouble(1));
        double z=Math.toRadians(angles.getDouble(2));
        double a=Math.cos(x),b=Math.cos(y),c=Math.cos(z);
        double p=Math.sin(x),q=Math.sin(y),r=Math.sin(z);
        // Blender XYZ Euler angles, expressed as the three rows of Rz Ry Rx.
        return new double[][]{{b*c,p*q*c-a*r,a*q*c+p*r},{b*r,p*q*r+a*c,a*q*r-p*c},{-q,p*b,a*b}};
    }

    static synchronized byte[] tones(String kind) throws InterruptedIOException {
        byte[] cached=TONES.get(kind);
        if(cached!=null)return cached;
        byte[] tile=new byte[TILE*TILE];
        if(kind.equals("solid"))Arrays.fill(tile,(byte)128);
        else {
            SurfaceDetail059 surface=new SurfaceDetail059(kind,TILE+1,3,1234,.5);
            double gain=kind.equals("fabric")?.42:.85;
            for(int y=0;y<TILE;y++) {
                checkInterrupted();
                for(int x=0;x<TILE;x++) {
                    surface.sample(x,TILE-1-y);
                    int v=(int)((1+gain*(surface.tone-1))*128+.5);
                    tile[y*TILE+x]=(byte)Math.max(0,Math.min(255,v));
                }
            }
        }
        TONES.put(kind,tile);
        return tile;
    }

    private static final class Material {
        final double[] color;
        final double rough,metal,periodU,periodV;
        final byte[] texture;
        final SketchMap059.Surface mapped;
        Material(JSONObject m,SketchMap059.Surface mapped) throws Exception {
            color=CreativeProtocol.vector(m.getJSONArray("color"),0,1);
            rough=m.getDouble("roughness");metal=m.getDouble("metallic");
            this.mapped=mapped;
            String kind=mapped==null?m.getString("texture"):mapped.kind;
            texture=mapped==null?tones(kind):null;
            switch(kind) {
                case "wood":periodU=1.7;periodV=.36;break;
                case "stone":periodU=periodV=.72;break;
                case "metal":periodU=.55;periodV=.4;break;
                case "fabric":periodU=periodV=.36;break;
                case "brick":periodU=periodV=1.56;break;
                case "asphalt":periodU=periodV=.65;break;
                case "concrete":periodU=periodV=.95;break;
                case "sand":periodU=periodV=.52;break;
                default:periodU=periodV=1;
            }
        }
    }

    private static final class Part {
        final Material material;
        final String shape;
        final double[] pos,half;
        final double[][] matrix;
        final double bevel;
        final int index;
        final boolean align;

        Part(JSONObject p,Material material,int index) throws Exception {
            this.material=material;this.index=p.optInt("uv_phase_index",index);
            shape=p.getString("shape");
            pos=CreativeProtocol.vector(p.getJSONArray("position"),-20,20);
            half=CreativeProtocol.vector(p.getJSONArray("size"),.015,20);
            for(int k=0;k<3;k++)half[k]*=.5;
            JSONArray angles=p.getJSONArray("rotation");
            matrix=rotation(angles);
            align=material!=null&&material.mapped!=null&&material.mapped.kind.equals("brick")
                    &&angles.getDouble(0)==0&&angles.getDouble(1)==0&&angles.getDouble(2)==0;
            bevel=p.getDouble("bevel");
        }

        // Support of a rotated surface, so a tilted sphere rests on the surface, not a box corner.
        double bound(double[] direction) {
            double x=0,y=0,z=0;
            for(int i=0;i<3;i++) {
                x+=matrix[i][0]*direction[i];y+=matrix[i][1]*direction[i];z+=matrix[i][2]*direction[i];
            }
            double w=half[0],d=half[1],h=half[2],ax=Math.abs(x),ay=Math.abs(y),az=Math.abs(z);
            if(shape.equals("box"))return ax*(w-bevel)+ay*(d-bevel)+az*(h-bevel)+Math.max(ax,Math.max(ay,az))*bevel;
            double radius=Math.sqrt(w*x*(w*x)+d*y*(d*y));
            if(shape.equals("sphere"))return Math.sqrt(radius*radius+h*z*(h*z));
            if(shape.equals("torus"))return .75*radius+Math.sqrt(.25*radius*(.25*radius)+h*z*(h*z));
            if(shape.equals("cone"))return Math.max(h*z,radius-h*z);
            return Math.max(radius+az*(h-bevel),radius*(1-bevel/Math.min(w,d))+az*h);
        }

        double[] limits(double[] direction) {
            double center=dot(pos,direction),hi=bound(direction);
            double lo=shape.equals("cone")?bound(new double[]{-direction[0],-direction[1],-direction[2]}):hi;
            return new double[]{center-lo,center+hi};
        }
    }

    static byte[] render(JSONObject recipe,String view) throws Exception {
        return render(recipe,view,null);
    }

    static byte[] render(JSONObject recipe,String view,SketchMap059.Surface surface) throws Exception {
        CreativeProtocol.validate(recipe);
        Map<String,Material> materials=new HashMap<>();
        JSONArray entries=recipe.getJSONArray("materials");
        for(int i=0;i<entries.length();i++) {
            checkInterrupted();
            JSONObject m=entries.getJSONObject(i);
            materials.put(m.getString("id"),new Material(m,i==0?surface:null));
        }
        JSONArray list=recipe.getJSONArray("parts");
        Part[] parts=new Part[list.length()];
        for(int i=0;i<parts.length;i++) {
            JSONObject part=list.getJSONObject(i);
            parts[i]=new Part(part,materials.get(part.getString("material")),i);
        }
        SketchRenderer059 renderer=new SketchRenderer059(view,parts);
        for(Part part:parts) {
            checkInterrupted();
            if(part.shape.equals("box"))box(part,(n,f)->renderer.face(part,n,f));
            else curved(part,(n,f)->renderer.face(part,n,f));
        }
        return renderer.finish();
    }

    private SketchRenderer059(String view,Part[] parts) throws IOException {
        switch(view) {
            case "front":eye=unit(0,-1,0);break;
            case "back":eye=unit(0,1,0);break;
            case "left":eye=unit(-1,0,0);break;
            case "right":eye=unit(1,0,0);break;
            case "top":eye=unit(0,0,1);break;
            case "studio":eye=unit(1.45,-2.25,1.15);break;
            default:throw new IOException("Nieznany kierunek szkicu.");
        }
        right=eye[0]==0&&eye[1]==0?unit(1,0,0):unit(-eye[1],eye[0],0);
        up=new double[]{-eye[2]*right[1],eye[2]*right[0],eye[0]*right[1]-eye[1]*right[0]};
        highlight=unit(eye[0]+KEY[0],eye[1]+KEY[1],eye[2]+KEY[2]);
        double[] down={-up[0],-up[1],-up[2]},z={0,0,1};
        double x0=Double.POSITIVE_INFINITY,x1=-x0,y0=x0,y1=-x0,z0=x0,area=0;
        for(Part part:parts) {
            double[] x=part.limits(right),y=part.limits(down);
            x0=Math.min(x0,x[0]);y0=Math.min(y0,y[0]);
            x1=Math.max(x1,x[1]);y1=Math.max(y1,y[1]);
            z0=Math.min(z0,part.limits(z)[0]);
            area+=(x[1]-x[0])*(y[1]-y[0]);
        }
        ground=z0;scale=.86*SIZE/Math.max(x1-x0,y1-y0);
        ox=SIZE*.5-(x0+x1)/2*scale;oy=SIZE*.478-(y0+y1)/2*scale;
        aa=scale*scale*area>5*SIZE*SIZE?1:2;
        side=SIZE*aa;
        colors=new int[side*side];
        depth=new double[side*side];Arrays.fill(depth,Double.NEGATIVE_INFINITY);
    }

    interface FaceSink {void face(double[] normal,double[][] points)throws InterruptedIOException;}
    static void emitGeometry(JSONObject p,FaceSink sink)throws Exception{
        Part part=new Part(p,null,0);
        if(part.shape.equals("box"))box(part,sink);else curved(part,sink);
    }
    private static void box(Part p,FaceSink sink) throws InterruptedIOException {
        double[] h=p.half,in={h[0]-p.bevel,h[1]-p.bevel,h[2]-p.bevel};
        for(int k=0;k<3;k++) {
            int i=(k+1)%3,j=(k+2)%3;
            for(int sign=-1;sign<=1;sign+=2) {
                double[] normal=new double[3];normal[k]=sign;
                double[][] polygon=new double[4][3];
                for(int m=0;m<4;m++) {
                    polygon[m][k]=sign*h[k];
                    polygon[m][i]=SIGNS[m][0]*in[i];
                    polygon[m][j]=SIGNS[m][1]*in[j];
                }
                sink.face(normal,polygon);
            }
            if(p.bevel==0)continue;
            for(int[] edge:SIGNS) {
                double[] normal=new double[3];
                normal[i]=edge[0];normal[j]=edge[1];
                double[][] polygon=new double[4][3];
                for(int m=0;m<4;m++) {
                    boolean outer=SIGNS[m][1]>0;
                    polygon[m][k]=SIGNS[m][0]*in[k];
                    polygon[m][i]=edge[0]*(outer?h[i]:in[i]);
                    polygon[m][j]=edge[1]*(outer?in[j]:h[j]);
                }
                sink.face(unit(normal),polygon);
            }
        }
        if(p.bevel==0)return;
        for(int n=0;n<8;n++) {
            double[] normal=new double[3];
            double[][] polygon=new double[3][3];
            for(int i=0;i<3;i++) {
                normal[i]=(n&(4>>i))==0?-1:1;
                for(int k=0;k<3;k++)polygon[k][i]=normal[i]*(k==i?h[i]:in[i]);
            }
            sink.face(unit(normal),polygon);
        }
    }

    private static double[] point(Part part,double angle,double[] ring) {
        double[] h=part.half;
        return new double[]{h[0]*ring[0]*Math.cos(angle),h[1]*ring[0]*Math.sin(angle),h[2]*ring[1]};
    }

    private static void curved(Part part,FaceSink sink) throws InterruptedIOException {
        double[] h=part.half;
        double[][] rings;
        boolean caps=false;
        if(part.shape.equals("sphere")||part.shape.equals("torus")) {
            rings=new double[13][2];
            boolean sphere=part.shape.equals("sphere");
            for(int i=0;i<rings.length;i++) {
                double a=sphere?(i-6)*Math.PI/12:i*Math.PI/6;
                rings[i][0]=sphere?Math.cos(a):.75+.25*Math.cos(a);
                rings[i][1]=Math.sin(a);
            }
        } else {
            caps=true;
            double edge=part.bevel/Math.min(h[0],h[1]);
            if(part.shape.equals("cone"))rings=new double[][]{{1,-1},{0,1}};
            else if(part.bevel==0)rings=new double[][]{{1,-1},{1,1}};
            else rings=new double[][]{{1-edge,-1},{1,-1+part.bevel/h[2]},
                                     {1,1-part.bevel/h[2]},{1-edge,1}};
        }
        for(int j=0;j<24;j++) {
            double t=j*Math.PI/12,end=(j+1)*Math.PI/12,mid=(t+end)*.5;
            if(caps)for(int k=0;k<rings.length;k+=rings.length-1) {
                double[] ring=rings[k];
                if(ring[0]>0)sink.face(new double[]{0,0,ring[1]},new double[][]{
                        {0,0,h[2]*ring[1]},point(part,t,ring),point(part,end,ring)});
            }
            for(int i=1;i<rings.length;i++) {
                double[] a=rings[i-1],b=rings[i];
                double rise=b[1]-a[1];
                double[] normal=unit(rise*Math.cos(mid)/h[0],rise*Math.sin(mid)/h[1],(a[0]-b[0])/h[2]);
                sink.face(normal,new double[][]{point(part,t,a),point(part,end,a),point(part,end,b),point(part,t,b)});
            }
        }
    }

    private int[] shade(Material m,double[] normal) {
        double key=Math.max(0,dot(normal,KEY)),rim=Math.max(0,dot(normal,RIM));
        double diffuse=(.22+.1*normal[2]+.92*key+.17*rim)*(1-.70*m.metal);
        double shine=(.035+.38*m.metal)*Math.pow(Math.max(0,dot(normal,highlight)),4+45*(1-m.rough));
        shine+=(.017+.08*m.metal)*Math.pow(1-Math.max(0,dot(normal,eye)),3);
        int[] rgb=new int[3];
        for(int i=0;i<3;i++) {
            double v=m.color[i]*diffuse+shine;
            if(v>.75)v=1-.25*Math.exp(-4*(v-.75));
            rgb[i]=(int)(.5+255*(v<=.0031308?12.92*v:1.055*Math.pow(v,1/2.4)-.055));
        }
        return rgb;
    }

    private void face(Part part,double[] normal,double[][] face) throws InterruptedIOException {
        checkInterrupted();
        double[] worldNormal=new double[3];
        for(int i=0;i<3;i++)worldNormal[i]=dot(part.matrix[i],normal);
        boolean visible=dot(worldNormal,eye)>=1e-7;
        boolean casts=eye[2]>0&&dot(worldNormal,CAST)>1e-6;
        if(!visible&&!casts)return;
        int k=0;
        for(int i=1;i<3;i++)if(Math.abs(normal[i])>Math.abs(normal[k]))k=i;
        int u=k==0?1:0,v=k==2?1:2;
        if(part.half[u]<part.half[v]){int swap=u;u=v;v=swap;}
        Material m=part.material;
        if(part.align&&u>v){int swap=u;u=v;v=swap;}
        int flip=((u+1)%3==v?1:-1)*(normal[k]>0?1:-1);
        double[][] screen=visible?new double[face.length][5]:null;
        double[][] floor=casts?new double[face.length][2]:null;
        double[] world=new double[3];
        for(int j=0;j<face.length;j++) {
            double[] raw=face[j];
            for(int i=0;i<3;i++)world[i]=dot(part.matrix[i],raw)+part.pos[i];
            if(visible) {
                screen[j][0]=(ox+scale*dot(right,world))*aa;
                screen[j][1]=(oy-scale*dot(up,world))*aa;
                screen[j][2]=dot(eye,world);
                // Keep rows of masonry continuous across adjacent template panels.
                screen[j][3]=TILE*(part.align?flip*world[u]/m.periodU:raw[u]/m.periodU+part.index*.382);
                screen[j][4]=TILE*(part.align?world[v]/m.periodV:flip*raw[v]/m.periodV+part.index*.618);
            }
            if(casts) {
                world[0]+=.19*(world[2]-ground);world[1]+=.11*(world[2]-ground);world[2]=ground;
                floor[j][0]=ox+scale*dot(right,world);floor[j][1]=oy-scale*dot(up,world);
            }
        }
        int[] lit=visible&&m.mapped==null?shade(m,worldNormal):null;
        SketchMap059.Shader shader=visible&&m.mapped!=null
                ?new SketchMap059.Shader(m.mapped,part.matrix,u,worldNormal,eye,part.align?flip:1):null;
        for(int j=2;j<face.length;j++) {
            if(casts)raster(floor[0],floor[j-1],floor[j],null,null,null);
            if(visible)raster(screen[0],screen[j-1],screen[j],m.texture,lit,shader);
        }
    }

    private static double[] gradient(double[] a,double[] b,double[] c,int i,double det) {
        double p=b[i]-a[i],q=c[i]-a[i];
        return new double[]{(p*(c[1]-a[1])-q*(b[1]-a[1]))/det,(q*(b[0]-a[0])-p*(c[0]-a[0]))/det};
    }

    private void raster(double[] a,double[] b,double[] c,byte[] tile,int[] lit,SketchMap059.Shader shader) {
        boolean floor=tile==null&&shader==null;
        int n=floor?SIZE:side;
        double[] dz=null,du=null,dv=null,origin=a;
        if(!floor) {
            double det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
            if(Math.abs(det)<1e-8)return;
            dz=gradient(a,b,c,2,det);du=gradient(a,b,c,3,det);dv=gradient(a,b,c,4,det);
        }
        // Half-open spans through pixel centres give shared edges to exactly one triangle.
        double[] tmp;
        if(a[1]>b[1]){tmp=a;a=b;b=tmp;}
        if(b[1]>c[1]){tmp=b;b=c;c=tmp;}
        if(a[1]>b[1]){tmp=a;a=b;b=tmp;}
        if(c[1]<=a[1])return;
        double slope=(c[0]-a[0])/(c[1]-a[1]);
        for(int pass=0;pass<2;pass++) {
            double[] f=pass==0?a:b,g=pass==0?b:c;
            if(f[1]>=g[1])continue;
            double step=(g[0]-f[0])/(g[1]-f[1]);
            int low=Math.max(0,(int)Math.ceil(f[1]-.5)),high=Math.min(n,(int)Math.ceil(g[1]-.5));
            for(int y=low;y<high;y++) {
                int start=(int)Math.ceil(a[0]+slope*(y+.5-a[1])-.5);
                int stop=(int)Math.ceil(f[0]+step*(y+.5-f[1])-.5);
                if(start>stop){int swap=start;start=stop;stop=swap;}
                start=Math.max(0,start);stop=Math.min(n,stop);
                if(stop<=start)continue;
                if(floor) {
                    Arrays.fill(shadow,y*n+start,y*n+stop,(byte)1);
                    continue;
                }
                double x0=start+.5-origin[0],y0=y+.5-origin[1];
                double z=origin[2]+dz[0]*x0+dz[1]*y0;
                double u=origin[3]+du[0]*x0+du[1]*y0;
                double v=origin[4]+dv[0]*x0+dv[1]*y0;
                for(int index=y*n+start;index<y*n+stop;index++) {
                    if(z>depth[index]) {
                        depth[index]=z;
                        int tx=(int)Math.floor(u)&(TILE-1),ty=(int)Math.floor(v)&(TILE-1);
                        int sample=ty*TILE+tx;
                        if(shader!=null)colors[index]=shader.pixel(sample);
                        else {
                            int tone=tile[sample]&255;
                            // Ten-bit slots let four samples add without carrying across channels.
                            colors[index]=1<<30|Math.min(255,lit[0]*tone>>7)<<20
                                    |Math.min(255,lit[1]*tone>>7)<<10|Math.min(255,lit[2]*tone>>7);
                        }
                    }
                    z+=dz[0];u+=du[0];v+=dv[0];
                }
            }
        }
    }

    private int sample(int index,int sky) {
        return colors[index]!=0?colors[index]:sky;
    }

    private byte[] finish() throws IOException {
        // Summed-area table for the soft shadow, without additional full-size images.
        int pitch=SIZE+1;
        int[] total=new int[pitch*pitch];
        for(int y=0;y<SIZE;y++) {
            int row=0;
            for(int x=0;x<SIZE;x++) {
                row+=shadow[y*SIZE+x];
                int i=y*pitch+x+1;
                total[i+pitch]=row+total[i];
            }
        }
        int[] offsets={-3,3,-3*side,3*side,-2*side-2,2*side-2,-2*side+2,2*side+2};
        byte[] rgb=new byte[SIZE*SIZE*3];
        for(int y=0;y<SIZE;y++) {
            checkInterrupted();
            int top=Math.max(0,y-9)*pitch,bottom=Math.min(SIZE,y+10)*pitch;
            double f=1-(double)y/SIZE;
            int grey=(int)(124+93*(1-f*f));
            for(int x=0;x<SIZE;x++) {
                int left=Math.max(0,x-9),right=Math.min(SIZE,x+10);
                int covered=total[bottom+right]-total[bottom+left]-total[top+right]+total[top+left];
                int base=grey-(47*covered/361);
                int sky=(base-8)<<20|base<<10|(base+10);
                int i=(y*side+x)*aa;
                int value=aa==1?sample(i,sky)*4:sample(i,sky)+sample(i+1,sky)+sample(i+side,sky)+sample(i+side+1,sky);
                int light=256;
                if(colors[i]!=0) {
                    // The fixed 14-pixel framing margin keeps the small neighbourhood inside the buffer.
                    for(int step:offsets) {
                        double delta=(depth[i+aa*step]-depth[i])*scale;
                        if(delta>3&&delta<28)light-=9;
                    }
                }
                int offset=3*(y*SIZE+x);
                rgb[offset]=(byte)(((value>>>22)&255)*light>>8);
                rgb[offset+1]=(byte)(((value>>>12)&255)*light>>8);
                rgb[offset+2]=(byte)(((value>>>2)&255)*light>>8);
            }
        }
        return MaterialEngine.png(SIZE,rgb,3);
    }
}
