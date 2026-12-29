package pl.localagent.ai;
import org.json.*;
import java.util.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.zip.*;

/** Procedural tileable texture maps. Pure Java; no model code or network. */
final class MaterialEngine {
    static double clamp(double x){return Math.max(0,Math.min(1,x));}
    static int byteValue(double x){return (int)Math.round(clamp(x)*255);}
    static final class Noise{
        final int grid;final double[] values,frac;final int[] first,next;
        Noise(int grid,int seed,int n){
            this.grid=grid;values=new double[grid*grid];Random r=new Random(seed);for(int i=0;i<values.length;i++)values[i]=r.nextDouble();
            frac=new double[n];first=new int[n];next=new int[n];
            for(int i=0;i<n;i++){double pos=(double)i*grid/(n-1);int p=(int)pos;double f=pos-p;first[i]=p%grid;next[i]=(p+1)%grid;frac[i]=f*f*(3-2*f);}
        }
        double at(int x,int y){double u=frac[x],v=frac[y];int a=first[x],b=next[x],c=first[y],d=next[y];return (values[c*grid+a]*(1-u)+values[c*grid+b]*u)*(1-v)+(values[d*grid+a]*(1-u)+values[d*grid+b]*u)*v;}
    }
    static final class Maps{
        final int n;
        final byte[] color,normal,rough,height;
        Maps(int n){this.n=n;color=new byte[n*n*3];normal=new byte[n*n*3];rough=new byte[n*n];height=new byte[n*n];}
    }
    static void edges(byte[] buf,int n,int channels){
        int stride=n*channels;for(int y=0;y<n;y++)System.arraycopy(buf,y*stride,buf,y*stride+stride-channels,channels);
        System.arraycopy(buf,0,buf,(n-1)*stride,stride);
    }
    static boolean edgesEqual(byte[] buf,int n,int channels){
        int stride=n*channels;for(int i=0;i<stride;i++)if(buf[i]!=buf[(n-1)*stride+i])return false;
        for(int y=0;y<n;y++)for(int j=0;j<channels;j++)if(buf[y*stride+j]!=buf[y*stride+stride-channels+j])return false;return true;
    }
    static Maps generate(JSONObject recipe)throws Exception{
        JSONObject r=MaterialProtocol.validate(recipe);
        int n=r.getInt("resolution"),seed=r.getInt("seed"),scale=(int)Math.round(r.getDouble("scale"));String kind=r.getString("kind");
        double[] base=CreativeProtocol.vector(r.getJSONArray("color"),0,1);double roughness=r.getDouble("roughness");
        Noise low=new Noise(Math.max(2,scale*2),seed,n),medium=new Noise(Math.max(4,scale*8),seed+7919,n),fine=new Noise(Math.max(16,scale*32),seed+15838,n);Random grainRng=new Random(seed+92731);
        float[] h=new float[n*n];Maps m=new Maps(n);
        for(int y=0;y<n;y++){
            if(Thread.interrupted())throw new InterruptedIOException("Anulowano generowanie.");
            double v=(double)y/(n-1);
            for(int x=0;x<n;x++){
                double u=(double)x/(n-1),a=low.at(x,y),b=medium.at(x,y),c=fine.at(x,y),f=.5*a+.3*b+.2*c,z,t,rr;
                switch(kind){
                    case "brick":{int rows=scale*4,cols=scale*2;double ry=v*rows-Math.floor(v*rows);int row=((int)(v*rows))%rows;double xx=u*cols+(row%2)*.5,rx=xx-Math.floor(xx),q=clamp(Math.min(Math.min(ry,1-ry),Math.min(rx,1-rx))*24);z=.17+.66*q+.08*f;t=.37+.63*q+.15*(a-.5);rr=.88-.13*q;break;}
                    case "wood":{double grain=Math.sin(2*Math.PI*(v*scale*12+.15*Math.sin(2*Math.PI*u*2)+.18*b));z=.5+.09*grain+.08*c;t=.96+.14*grain+.18*(a-.5);rr=roughness+.07*grain;break;}
                    case "metal":{double grain=Math.sin(2*Math.PI*v*scale*32);z=.5+.04*grain+.04*c;t=.93+.09*grain+.1*(a-.5);rr=roughness+.08*(b-.5);break;}
                    case "fabric":{double weave=Math.sin(2*Math.PI*u*scale*40)*Math.sin(2*Math.PI*v*scale*40);z=.5+.2*weave+.06*c;t=.9+.16*weave+.1*(a-.5);rr=.92;break;}
                    case "asphalt":{double random=grainRng.nextDouble(),gran=clamp((c-.35)*1.6),pebble=clamp(.65*gran+.35*random);z=.26+.33*pebble+.12*b;t=.70+.44*pebble+.17*a+.18*(random-.5);rr=.88+.08*(f-.5);break;}
                    case "sand":z=.36+.3*c+.12*b;t=.85+.25*c+.16*a;rr=.94;break;
                    case "concrete":z=.45+.16*b+.09*c;t=.82+.29*a+.2*c;rr=roughness+.1*(b-.5);break;
                    default:z=.16+.64*f;t=.69+.52*f;rr=roughness+.14*(c-.5);
                }
                int i=y*n+x;h[i]=(float)clamp(z);for(int j=0;j<3;j++)m.color[i*3+j]=(byte)byteValue(base[j]*Math.max(0,Math.min(1.3,t)));
                m.rough[i]=(byte)byteValue(rr);m.height[i]=(byte)byteValue(h[i]);
            }
        }
        int period=n-1;
        for(int y=0;y<n;y++){
            if(Thread.interrupted())throw new InterruptedIOException("Anulowano generowanie.");
            for(int x=0;x<n;x++){
                int xx=x%period,yy=y%period,i=(y*n+x)*3;
                double dx=(h[yy*n+(xx+1)%period]-h[yy*n+(xx+period-1)%period])*2.4,dy=(h[((yy+1)%period)*n+xx]-h[((yy+period-1)%period)*n+xx])*2.4,mag=Math.sqrt(1+dx*dx+dy*dy);
                m.normal[i]=(byte)byteValue(.5-.5*dx/mag);m.normal[i+1]=(byte)byteValue(.5+.5*dy/mag);m.normal[i+2]=(byte)byteValue(.5+.5/mag);
            }
        }
        edges(m.color,n,3);edges(m.normal,n,3);edges(m.rough,n,1);edges(m.height,n,1);
        return m;
    }
    static void chunk(DataOutputStream out,String type,byte[] data)throws IOException{
        byte[] t=type.getBytes(StandardCharsets.US_ASCII);CRC32 crc=new CRC32();crc.update(t);crc.update(data);
        out.writeInt(data.length);out.write(t);out.write(data);out.writeInt((int)crc.getValue());
    }
    static byte[] png(int n,byte[] map,int channels)throws IOException{
        ByteArrayOutputStream bytes=new ByteArrayOutputStream();DataOutputStream out=new DataOutputStream(bytes);
        out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});
        ByteArrayOutputStream header=new ByteArrayOutputStream();DataOutputStream h=new DataOutputStream(header);
        h.writeInt(n);h.writeInt(n);h.writeByte(8);h.writeByte(channels==3?2:0);h.writeByte(0);h.writeByte(0);h.writeByte(0);
        chunk(out,"IHDR",header.toByteArray());
        ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream zip=new DeflaterOutputStream(compressed)){for(int y=0;y<n;y++){zip.write(0);zip.write(map,y*n*channels,n*channels);}}
        chunk(out,"IDAT",compressed.toByteArray());chunk(out,"IEND",new byte[0]);out.flush();return bytes.toByteArray();
    }
    static void writeMaps(File dir,Maps m,JSONObject report)throws Exception{
        if(!dir.mkdir())throw new IOException("Katalog materiału już istnieje.");
        String[] names={"basecolor.png","normal.png","roughness.png","height.png"};byte[][] maps={m.color,m.normal,m.rough,m.height};int[] channels={3,3,1,1};
        for(int i=0;i<4;i++){if(!edgesEqual(maps[i],m.n,channels[i]))throw new IOException("Niezgodny brzeg.");try(FileOutputStream file=new FileOutputStream(new File(dir,names[i]))){file.write(png(m.n,maps[i],channels[i]));}}
        report.put("maps",new JSONArray(Arrays.asList(names))).put("edge_continuity","exact duplicated boundary on all 4 maps");
        try(FileOutputStream file=new FileOutputStream(new File(dir,"report.json"))){file.write(report.toString(2).getBytes(StandardCharsets.UTF_8));}
    }
    static void write(File dir,JSONObject recipe)throws Exception{
        Maps m=generate(recipe);
        JSONObject report=new JSONObject().put("recipe",recipe).put("note","Proceduralne materiały, nie fotografie. Basecolor sRGB; normal/roughness/height w danych liniowych. Normal tangent OpenGL +Y.");
        writeMaps(dir,m,report);
    }
}
