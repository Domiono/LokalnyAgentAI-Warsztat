package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.json.*;

final class SketchGlb060 {
    static final int EXPORT=320,CAP=4*1024*1024;
    final ByteArrayOutputStream data=new ByteArrayOutputStream();
    final JSONArray views=new JSONArray(),accessors=new JSONArray(),materials=new JSONArray(),meshes=new JSONArray(),nodes=new JSONArray(),roots=new JSONArray(),images=new JSONArray(),textures=new JSONArray();
    static byte[] build(JSONObject recipe)throws Exception{return new SketchGlb060().write(CreativeProtocol.validate(recipe));}
    static double[] yUp(double[] p){return new double[]{p[0],p[2],-p[1]};}
    static double[] sub(double[] a,double[] b){return new double[]{a[0]-b[0],a[1]-b[1],a[2]-b[2]};}
    static double[] cross(double[] a,double[] b){return new double[]{a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
    static int srgb(double v){v=Math.max(0,Math.min(v,1));return Math.max(0,Math.min(255,(int)((v<=.0031308?12.92*v:1.055*Math.pow(v,1/2.4)-.055)*255+.5)));}
    static JSONArray array(float[] v)throws Exception{JSONArray a=new JSONArray();for(float x:v)a.put((double)x);return a;}
    static double[] period(String s){switch(s){case "wood":return new double[]{1.7,.36};case "stone":return new double[]{.72,.72};case "metal":return new double[]{.55,.4};case "fabric":return new double[]{.36,.36};default:return new double[]{1,1};}}
    static byte[] texture(JSONObject m)throws Exception{
        int n=SketchRenderer059.TILE;byte[] tone=SketchRenderer059.tones(m.getString("texture")),raw=new byte[n*n*3];
        double[] rgb=CreativeProtocol.vector(m.getJSONArray("color"),0,1);
        for(int i=0;i<tone.length;i++)for(int j=0;j<3;j++)raw[i*3+j]=(byte)srgb(rgb[j]*((tone[i]&255)/128.));
        return MaterialEngine.png(n,raw,3);
    }
    int view(byte[] blob,int stride)throws Exception{
        while(data.size()%4!=0)data.write(0);
        JSONObject v=new JSONObject().put("buffer",0).put("byteOffset",data.size()).put("byteLength",blob.length);
        if(stride>0)v.put("byteStride",stride).put("target",34962);
        if(data.size()+blob.length>CAP)throw new IOException("Szkic przekracza limit eksportu GLB.");
        data.write(blob);views.put(v);return views.length()-1;
    }
    int accessor(int v,int count,int offset,String type,float[] lo,float[] hi)throws Exception{
        JSONObject a=new JSONObject().put("bufferView",v).put("byteOffset",offset).put("componentType",5126).put("count",count).put("type",type);
        if(lo!=null)a.put("min",array(lo)).put("max",array(hi));accessors.put(a);return accessors.length()-1;
    }
    byte[] write(JSONObject r)throws Exception{
        JSONArray ms=r.getJSONArray("materials");Map<String,Integer> ids=new HashMap<>();
        for(int i=0;i<ms.length();i++){
            JSONObject m=ms.getJSONObject(i);String id=m.getString("id");ids.put(id,i);
            JSONArray rgb=new JSONArray(m.getJSONArray("color").toString()).put(1);
            JSONObject pbr=new JSONObject().put("baseColorFactor",rgb).put("metallicFactor",m.getDouble("metallic")).put("roughnessFactor",m.getDouble("roughness"));
            if(!m.getString("texture").equals("solid")){
                images.put(new JSONObject().put("bufferView",view(texture(m),0)).put("mimeType","image/png"));
                textures.put(new JSONObject().put("source",images.length()-1));
                pbr.put("baseColorFactor",new JSONArray().put(1).put(1).put(1).put(1)).put("baseColorTexture",new JSONObject().put("index",textures.length()-1));
            }
            materials.put(new JSONObject().put("name",id).put("pbrMetallicRoughness",pbr));
        }
        JSONArray ps=r.getJSONArray("parts");
        for(int i=0;i<ps.length();i++){
            JSONObject p=ps.getJSONObject(i);final int index=p.optInt("uv_phase_index",i);int mi=ids.get(p.getString("material"));JSONObject m=ms.getJSONObject(mi);
            double[] period=period(m.getString("texture")),half=CreativeProtocol.vector(p.getJSONArray("size"),.015,20),pos=CreativeProtocol.vector(p.getJSONArray("position"),-20,20);
            for(int j=0;j<3;j++)half[j]*=.5;
            double[][] rot=SketchRenderer059.rotation(p.getJSONArray("rotation"));
            // Max 24 rings × 12 quads × 6 vertices × 32 bytes, bounded per part.
            ByteBuffer payload=ByteBuffer.allocate(1728*32).order(ByteOrder.LITTLE_ENDIAN);
            float[] low={Float.POSITIVE_INFINITY,Float.POSITIVE_INFINITY,Float.POSITIVE_INFINITY},high={Float.NEGATIVE_INFINITY,Float.NEGATIVE_INFINITY,Float.NEGATIVE_INFINITY};
            SketchRenderer059.emitGeometry(p,(n,face)->{
                if(Thread.currentThread().isInterrupted())throw new InterruptedIOException("Anulowano eksport.");
                int k=0;for(int j=1;j<3;j++)if(Math.abs(n[j])>Math.abs(n[k]))k=j;
                int u=k==0?1:0,v=k==2?1:2;if(half[u]<half[v]){int temp=u;u=v;v=temp;}
                int flip=((u+1)%3==v?1:-1)*(n[k]>0?1:-1);
                double[] nw=new double[3];for(int j=0;j<3;j++)nw[j]=SketchRenderer059.dot(rot[j],n);nw=yUp(nw);
                for(int z=1;z<face.length-1;z++){
                    double[][] tri={face[0],face[z],face[z+1]};
                    double area=SketchRenderer059.dot(cross(sub(tri[1],tri[0]),sub(tri[2],tri[0])),n);
                    if(Math.abs(area)<1e-12)continue;if(area<0){double[] t=tri[1];tri[1]=tri[2];tri[2]=t;}
                    for(double[] pt:tri){
                        double[] world=new double[3];for(int j=0;j<3;j++)world[j]=SketchRenderer059.dot(rot[j],pt)+pos[j];world=yUp(world);
                        for(int j=0;j<3;j++){float x=(float)world[j];low[j]=Math.min(low[j],x);high[j]=Math.max(high[j],x);payload.putFloat(x);}
                        for(double x:nw)payload.putFloat((float)x);
                        payload.putFloat((float)(pt[u]/period[0]+index*.382)).putFloat((float)(flip*pt[v]/period[1]+index*.618));
                    }
                }
            });
            int length=payload.position(),count=length/32;if(count<=0)throw new IOException("Brak trójkątów szkicu.");
            int b=view(Arrays.copyOf(payload.array(),length),32);
            JSONObject attrs=new JSONObject().put("POSITION",accessor(b,count,0,"VEC3",low,high)).put("NORMAL",accessor(b,count,12,"VEC3",null,null)).put("TEXCOORD_0",accessor(b,count,24,"VEC2",null,null));
            String name=p.getString("name");meshes.put(new JSONObject().put("name",name).put("primitives",new JSONArray().put(new JSONObject().put("attributes",attrs).put("material",mi).put("mode",4))));
            nodes.put(new JSONObject().put("name",name).put("mesh",i));roots.put(i);
        }
        while(data.size()%4!=0)data.write(0);
        JSONObject doc=new JSONObject().put("asset",new JSONObject().put("version","2.0").put("generator","Bob local sketch")).put("scene",0).put("scenes",new JSONArray().put(new JSONObject().put("nodes",roots))).put("nodes",nodes).put("meshes",meshes).put("materials",materials).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",data.size()))).put("bufferViews",views).put("accessors",accessors);
        if(images.length()>0)doc.put("images",images).put("textures",textures);
        return pack(doc);
    }
    byte[] pack(JSONObject doc)throws Exception{
        byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-js.length%4)%4,total=28+js.length+pad+data.size();if(total>CAP)throw new IOException("Szkic przekracza limit eksportu GLB.");
        ByteBuffer result=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);
        result.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+pad).putInt(0x4e4f534a).put(js);for(int i=0;i<pad;i++)result.put((byte)32);
        result.putInt(data.size()).putInt(0x004e4942).put(data.toByteArray());return result.array();
    }
}
