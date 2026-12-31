package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class GlbTerrain064{
 static final String BAD="Nie utworzyłem terenu. Wymagam nieprzezroczystej szarej mapy wysokości PNG 8-bit i wymiarów 0,1–200 m, wysokość do 50 m.",NUM="([0-9]{1,3}(?:[.,][0-9]{1,2})?)";
 static String[] request(String t){
  Matcher m=Pattern.compile("(?iu)(?:zbuduj|utwórz|utworz|zrób|zrob) teren z mapy wysoko[śs]ci ([A-Za-z0-9_./-]{1,160}\\.png) szeroko[śs][ćc] "+NUM+" m g[lł][ęe]boko[śs][ćc] "+NUM+" m wysoko[śs][ćc] "+NUM+" m[?!]?").matcher(t.trim());
  return m.matches()?new String[]{m.group(1),m.group(2),m.group(3),m.group(4)}:null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static GlbFit062.Result build(File cache,byte[] raw,String[] req)throws Exception{
  double W=Double.parseDouble(req[1].replace(',','.')),D=Double.parseDouble(req[2].replace(',','.')),H=Double.parseDouble(req[3].replace(',','.'));need(W>=.1&&W<=200&&D>=.1&&D<=200&&H>=.1&&H<=50);
  PngAlpha056.Decoded image=PngAlpha056.decode(raw);int w=image.w,h=image.h,ch=image.ch;need(w>=2&&h>=2&&image.opaque==w*h);
  byte[] pixels=image.pixels;if(ch>=3)for(int i=0;i<w*h;i++){int j=i*ch;need(pixels[j]==pixels[j+1]&&pixels[j]==pixels[j+2]);}
  int gw=Math.min(w,32),gh=Math.min(h,32),N=2*(gw-1)*(gh-1);double[][][] grid=new double[gh][gw][3];
  for(int y=0;y<gh;y++){int sy=(2*y*(h-1)+gh-1)/(2*(gh-1));for(int x=0;x<gw;x++){int sx=(2*x*(w-1)+gw-1)/(2*(gw-1));int v=pixels[(sy*w+sx)*ch]&255;grid[y][x]=new double[]{W*(x/(double)(gw-1)-.5),H*v/255.,D*(y/(double)(gh-1)-.5)};}}
  GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);
  for(int y=0;y<gh-1;y++)for(int x=0;x<gw-1;x++){
   double u=x/(double)(gw-1),u1=(x+1)/(double)(gw-1),v=y/(double)(gh-1),v1=(y+1)/(double)(gh-1);
   double[] a=grid[y][x],b=grid[y+1][x],c=grid[y+1][x+1],d=grid[y][x+1];
   g.tri(a,b,c,new double[][]{{u,v},{u,v1},{u1,v1}});g.tri(a,c,d,new double[][]{{u,v},{u1,v1},{u1,v}});
  }
  need(g.b.position()==g.b.capacity());
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob heightmap terrain\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"teren\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.25,0.34,0.19,1],\"roughnessFactor\":0.65,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File file=File.createTempFile("terrain-",".glb",cache);
  try{GlbFit062.write(file,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(file)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   if(m.triangles!=N||Math.abs(m.dims[0]-W)>1e-5||Math.abs(m.dims[2]-D)>1e-5)throw new IOException(BAD);
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);
   JSONObject report=new JSONObject().put("grid",new JSONArray().put(gw).put(gh)).put("source_pixels",new JSONArray().put(w).put(h)).put("source_sha256",ArtifactPhoto.sha(raw)).put("dimensions_m",GlbFit062.array(m.dims)).put("height_scale_m",H).put("height_min_m",m.lo[1]).put("height_max_m",m.hi[1]).put("triangles",N).put("open_surface",true).put("sampling","nearest, linear grayscale 0..255, row 0 at negative Z");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem teren 3D z mapy wysokości: siatka %d × %d, %d trójkątów, wysokość od %.2f do %.2f m. Rzeczywista siatka GLB, UV i podgląd w ZIP. To powierzchnia low-poly; bez automatycznych kolizji, roślin i tekstury. Oryginał PNG bez zmian.",gw,gh,N,m.lo[1],m.hi[1]);return r;
  }finally{file.delete();}
 }
}
