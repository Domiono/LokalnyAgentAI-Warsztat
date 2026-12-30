package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.DeflaterOutputStream;
import java.nio.*;
import org.json.*;

final class SilhouetteGlb060 {
    static final String BAD="Nie przygotowałem bryły. Wymagam przezroczystego PNG RGBA 8-bit, z czytelną sylwetką. Podaj szerokość 2–400 cm i grubość 0,2–50 cm.";
    static final String HELP="Wpisz np. „Wytłocz sylwetkę z pliku znak.png szerokość 60 cm grubość 3 cm”.";
    static final Pattern PAT=Pattern.compile("(?iu)(?:wytłocz|wytlocz|wyekstruduj)\\s+sylwetk[ęe]\\s+(?:png\\s+)?z\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+szeroko[śs][ćc]\\s+([0-9]{1,4}(?:[.,][0-9]{1,3})?)\\s+cm\\s+grubo[śs][ćc]\\s+([0-9]{1,4}(?:[.,][0-9]{1,3})?)\\s+cm[.!?]?");
    static String[] request(String text){
        Matcher m=PAT.matcher(text.trim());if(m.matches())return new String[]{m.group(1),m.group(2),m.group(3)};
        String t=NaturalChat.fold(text);return t.startsWith("wytlocz sylwetke")||t.startsWith("wyekstruduj sylwetke")?new String[0]:null;
    }
    static final class Result{final byte[] glb,preview;final int w,h,triangles;Result(byte[] a,byte[] b,int w,int h,int t){glb=a;preview=b;this.w=w;this.h=h;triangles=t;}
        String answer(){return "Przygotowałem przybliżoną bryłę z maski alfa: siatka "+w+" × "+h+", "+triangles+" trójkątów. Wytłoczenie płaskiej sylwetki, nie pełne odtworzenie obiektu 3D. Oryginał PNG bez zmian. Zapisz GLB poniżej.";}}
    static boolean on(boolean[] mask,int w,int h,int x,int y){return x>=0&&x<w&&y>=0&&y<h&&mask[y*w+x];}
    static byte[] png(int w,int h,byte[] rgb)throws Exception{
        ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream b=new DataOutputStream(header)){b.writeInt(w);b.writeInt(h);b.write(new byte[]{8,2,0,0,0});}
        ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(rgb,y*w*3,w*3);}}
        ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream out=new DataOutputStream(bytes)){out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(out,"IHDR",header.toByteArray());TrimPng056.chunk(out,"IDAT",compressed.toByteArray());TrimPng056.chunk(out,"IEND",new byte[0]);}
        return bytes.toByteArray();
    }
    static void quad(ByteBuffer out,double[] n,double[][] pts,double[][] uv){
        for(int i:new int[]{0,1,2,0,2,3}){for(double x:pts[i])out.putFloat((float)x);for(double x:n)out.putFloat((float)x);for(double x:uv[i])out.putFloat((float)x);}
    }
    static Result build(byte[] raw,double width,double depth)throws Exception{
        if(!Double.isFinite(width)||!Double.isFinite(depth)||width<.02||width>4||depth<.002||depth>.5)throw new IOException(BAD);
        PngAlpha056.Decoded d=PngAlpha056.decode(raw);if(d.ch!=4||d.zero==0||d.opaque+d.partial==0)throw new IOException(BAD);
        int x0=d.w,y0=d.h,x1=-1,y1=-1;
        for(int y=0;y<d.h;y++)for(int x=0;x<d.w;x++)if((d.pixels[(y*d.w+x)*4+3]&255)>=128){x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y);}
        if(x1<0)throw new IOException(BAD);
        int bw=x1-x0+1,bh=y1-y0+1,major=Math.max(bw,bh);
        double H=width*bh/bw;if(H<.002||H>4)throw new IOException(BAD);
        int w=Math.min(bw,Math.max(1,(int)Math.floor(bw*32./major+.5))),h=Math.min(bh,Math.max(1,(int)Math.floor(bh*32./major+.5)));
        boolean[] mask=new boolean[w*h];byte[] rgb=new byte[w*h*3];int count=0;
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            int sx=x0+Math.min(bw-1,((2*x+1)*bw)/(2*w)),sy=y0+Math.min(bh-1,((2*y+1)*bh)/(2*h)),i=(sy*d.w+sx)*4,j=y*w+x;
            if((d.pixels[i+3]&255)>=128){mask[j]=true;count++;System.arraycopy(d.pixels,i,rgb,j*3,3);}
        }
        if(count==0)throw new IOException(BAD);
        for(int y=0;y<h-1;y++)for(int x=0;x<w-1;x++){boolean a=mask[y*w+x],b=mask[y*w+x+1],c=mask[(y+1)*w+x],e=mask[(y+1)*w+x+1];if(a==e&&b==c&&a!=b)throw new IOException(BAD);}
        ByteBuffer faces=ByteBuffer.allocate(count*12*32).order(ByteOrder.LITTLE_ENDIAN),sides=ByteBuffer.allocate(count*24*32).order(ByteOrder.LITTLE_ENDIAN);
        double A=width/w,B=H/h,half=depth/2;double[][] uv={{0,0},{1,0},{1,1},{0,1}};
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            if(!on(mask,w,h,x,y))continue;
            double l=x*A-width/2,r=l+A,top=H-y*B,bot=top-B,u0=(double)x/w,u1=(double)(x+1)/w,v0=(double)y/h,v1=(double)(y+1)/h;
            quad(faces,new double[]{0,0,1},new double[][]{{l,bot,half},{r,bot,half},{r,top,half},{l,top,half}},new double[][]{{u0,v1},{u1,v1},{u1,v0},{u0,v0}});
            quad(faces,new double[]{0,0,-1},new double[][]{{r,bot,-half},{l,bot,-half},{l,top,-half},{r,top,-half}},new double[][]{{u1,v1},{u0,v1},{u0,v0},{u1,v0}});
            if(!on(mask,w,h,x-1,y))quad(sides,new double[]{-1,0,0},new double[][]{{l,bot,-half},{l,bot,half},{l,top,half},{l,top,-half}},uv);
            if(!on(mask,w,h,x+1,y))quad(sides,new double[]{1,0,0},new double[][]{{r,bot,half},{r,bot,-half},{r,top,-half},{r,top,half}},uv);
            if(!on(mask,w,h,x,y-1))quad(sides,new double[]{0,1,0},new double[][]{{l,top,half},{r,top,half},{r,top,-half},{l,top,-half}},uv);
            if(!on(mask,w,h,x,y+1))quad(sides,new double[]{0,-1,0},new double[][]{{l,bot,-half},{r,bot,-half},{r,bot,half},{l,bot,half}},uv);
        }
        byte[] tex=png(w,h,rgb);SketchGlb060 writer=new SketchGlb060();int tv=writer.view(tex,0);
        JSONArray primitives=new JSONArray();int i=0,triangles=0;
        for(ByteBuffer mesh:new ByteBuffer[]{faces,sides}){
            int length=mesh.position(),num=length/32;triangles+=num/3;
            byte[] rawmesh=Arrays.copyOf(mesh.array(),length);int view=writer.view(rawmesh,32);
            ByteBuffer bb=ByteBuffer.wrap(rawmesh).order(ByteOrder.LITTLE_ENDIAN);
            float[] lo={Float.POSITIVE_INFINITY,Float.POSITIVE_INFINITY,Float.POSITIVE_INFINITY},hi={Float.NEGATIVE_INFINITY,Float.NEGATIVE_INFINITY,Float.NEGATIVE_INFINITY};
            for(int j=0;j<num;j++)for(int k=0;k<3;k++){float v=bb.getFloat(j*32+k*4);lo[k]=Math.min(lo[k],v);hi[k]=Math.max(hi[k],v);}
            JSONObject attrs=new JSONObject().put("POSITION",writer.accessor(view,num,0,"VEC3",lo,hi)).put("NORMAL",writer.accessor(view,num,12,"VEC3",null,null)).put("TEXCOORD_0",writer.accessor(view,num,24,"VEC2",null,null));
            primitives.put(new JSONObject().put("attributes",attrs).put("material",i++).put("mode",4));
        }
        JSONObject textured=new JSONObject().put("name","obraz").put("pbrMetallicRoughness",new JSONObject().put("baseColorTexture",new JSONObject().put("index",0)).put("metallicFactor",0).put("roughnessFactor",.75));
        JSONObject side=new JSONObject().put("name","boki").put("pbrMetallicRoughness",new JSONObject().put("baseColorFactor",new JSONArray().put(.35).put(.35).put(.35).put(1)).put("metallicFactor",0).put("roughnessFactor",.75));
        while(writer.data.size()%4!=0)writer.data.write(0);
        JSONObject doc=new JSONObject().put("asset",new JSONObject().put("version","2.0").put("generator","Bob silhouette grid")).put("scene",0).put("scenes",new JSONArray().put(new JSONObject().put("nodes",new JSONArray().put(0)))).put("nodes",new JSONArray().put(new JSONObject().put("mesh",0).put("name","sylwetka"))).put("meshes",new JSONArray().put(new JSONObject().put("name","sylwetka").put("primitives",primitives))).put("materials",new JSONArray().put(textured).put(side)).put("textures",new JSONArray().put(new JSONObject().put("source",0).put("sampler",0))).put("samplers",new JSONArray().put(new JSONObject().put("magFilter",9728).put("minFilter",9728).put("wrapS",33071).put("wrapT",33071))).put("images",new JSONArray().put(new JSONObject().put("bufferView",tv).put("mimeType","image/png"))).put("bufferViews",writer.views).put("accessors",writer.accessors).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",writer.data.size())));
        return new Result(writer.pack(doc),tex,w,h,triangles);
    }
}
