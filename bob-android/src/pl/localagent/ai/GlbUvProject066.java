package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class GlbUvProject066 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie utworzyłem mapowania UV. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, jednej siatki z jednym prymitywem trójkątów bez istniejących UV0, niezerowego rzutu wybranej płaszczyzny XY, XZ lub YZ. Oryginał bez zmian.";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:utwórz|utworz|zbuduj|wygeneruj)\\s+(?:płaskie|plaskie)\\s+UV\\s+(?:dla|w)\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(?:na płaszczyźnie|na plaszczyznie)\\s+(XY|XZ|YZ)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2).toUpperCase(Locale.ROOT)}:null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int idx(Object v)throws Exception{return GlbScene060.idx(v);}
 static GlbFit062.Result build(File cache,byte[] raw,String axis)throws Exception{
  need(raw.length>=28&&raw.length<=CAP);ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);need(h.getInt()==0x46546c67&&h.getInt()==2&&h.getInt()==raw.length);int n=h.getInt();need(h.getInt()==0x4e4f534a&&n>=0&&n<=80000&&n%4==0&&28+n<=raw.length);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);need("2.0".equals(doc.getJSONObject("asset").getString("version"))&&doc.getJSONArray("scenes").length()==1&&(!doc.has("scene")||idx(doc.get("scene"))==0));GlbFit062.check(doc,0);
  ByteBuffer bin=ByteBuffer.wrap(raw,28+n,raw.length-28-n).slice().order(ByteOrder.LITTLE_ENDIAN);byte[] prefix=Arrays.copyOfRange(raw,28+n,raw.length);
  File input=File.createTempFile("uv-source-",".glb",cache),output=null;
  try{
   GlbFit062.write(input,raw);GlbScene060.Metrics m=new GlbScene060.Metrics();List<double[][]> before=new ArrayList<>();try(FileInputStream in=new FileInputStream(input)){GlbScene060.inspect(in.getChannel(),before,null,m);}
   need(Arrays.asList("XY","XZ","YZ").contains(axis)&&doc.getJSONArray("meshes").length()==1&&doc.getJSONArray("meshes").getJSONObject(0).getJSONArray("primitives").length()==1&&before.size()<=10000);
   JSONObject p=doc.getJSONArray("meshes").getJSONObject(0).getJSONArray("primitives").getJSONObject(0),attrs=p.getJSONObject("attributes");need(!attrs.has("TEXCOORD_0")&&(!p.has("mode")||idx(p.get("mode"))==4));
   JSONArray acc=doc.getJSONArray("accessors"),views=doc.getJSONArray("bufferViews");JSONObject a=acc.getJSONObject(idx(attrs.get("POSITION"))),v=views.getJSONObject(idx(a.get("bufferView")));int count=idx(a.get("count")),stride=v.optInt("byteStride",12),base=v.optInt("byteOffset",0)+a.optInt("byteOffset",0);need(count>=3&&count<=100000);
   double[][] pos=new double[count][3];for(int i=0;i<count;i++)for(int k=0;k<3;k++){double x=bin.getFloat(base+i*stride+k*4);need(Double.isFinite(x)&&Math.abs(x)<=10000);pos[i][k]=x;}
   int[] refs;if(p.has("indices")){a=acc.getJSONObject(idx(p.get("indices")));v=views.getJSONObject(idx(a.get("bufferView")));base=v.optInt("byteOffset",0)+a.optInt("byteOffset",0);int type=idx(a.get("componentType")),step=type==5121?1:type==5123?2:4;refs=new int[idx(a.get("count"))];for(int i=0;i<refs.length;i++){int b=base+i*step;refs[i]=step==1?bin.get(b)&255:step==2?Short.toUnsignedInt(bin.getShort(b)):bin.getInt(b);need(refs[i]>=0&&refs[i]<count);}}
   else{refs=new int[count];for(int i=0;i<count;i++)refs[i]=i;}need(refs.length>0&&refs.length%3==0);
   int[] axes=axis.equals("XY")?new int[]{0,1}:axis.equals("XZ")?new int[]{0,2}:new int[]{1,2};
   double[] lo={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},hi={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};
   for(int i:refs)for(int k=0;k<2;k++){lo[k]=Math.min(lo[k],pos[i][axes[k]]);hi[k]=Math.max(hi[k],pos[i][axes[k]]);}need(hi[0]-lo[0]>=1e-8&&hi[1]-lo[1]>=1e-8);
   float[][] uv=new float[count][2];for(int i=0;i<count;i++)for(int k=0;k<2;k++)uv[i][k]=(float)Math.max(0,Math.min(1,(pos[i][axes[k]]-lo[k])/(hi[k]-lo[k])));
   for(int i=0;i<refs.length;i+=3){float[] A=uv[refs[i]],B=uv[refs[i+1]],C=uv[refs[i+2]];double area=((double)B[0]-A[0])*((double)C[1]-A[1])-((double)B[1]-A[1])*((double)C[0]-A[0]);need(Math.abs(area)>=1e-10);}
   int offset=prefix.length;ByteBuffer data=ByteBuffer.allocate(offset+count*8).order(ByteOrder.LITTLE_ENDIAN);data.put(prefix);for(float[] u:uv)data.putFloat(u[0]).putFloat(u[1]);
   int vi=views.length();views.put(new JSONObject().put("buffer",0).put("byteOffset",offset).put("byteLength",count*8).put("target",34962));int ai=acc.length();acc.put(new JSONObject().put("bufferView",vi).put("componentType",5126).put("count",count).put("type","VEC2"));attrs.put("TEXCOORD_0",ai);doc.getJSONArray("buffers").getJSONObject(0).put("byteLength",data.capacity());
   byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+data.capacity();need(total<=CAP);
   ByteBuffer packed=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);packed.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)packed.put((byte)32);packed.putInt(data.capacity()).putInt(0x004e4942).put(data.array());
   byte[] out=packed.array();need(Arrays.equals(prefix,Arrays.copyOfRange(data.array(),0,offset)));output=File.createTempFile("uv-copy-",".glb",cache);GlbFit062.write(output,out);List<double[][]> after=new ArrayList<>();try(FileInputStream in=new FileInputStream(output)){GlbScene060.inspect(in.getChannel(),after);}
   need(before.size()==after.size());for(int i=0;i<before.size();i++)for(int k=0;k<3;k++)need(Arrays.equals(before.get(i)[k],after.get(i)[k]));
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(after,"iso",null);JSONObject report=new JSONObject().put("axis_local",axis).put("uv_count",count).put("triangles",refs.length/3).put("scene_triangles",after.size()).put("projection_bounds",new JSONArray().put(GlbFit062.array(lo)).put(GlbFit062.array(hi))).put("bin_prefix_unchanged",true).put("uv_byte_offset",offset).put("uv_range",new JSONArray().put(0).put(1)).put("notes","Planar local projection, zero-area projected triangles rejected. No overlap/island guarantee, no automatic complex UV unwrap, geometry unchanged.");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",out);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer="Dodałem płaskie UV0 na płaszczyźnie "+axis+" lokalnej siatki: "+count+" współrzędnych, "+(refs.length/3)+" trójkątów. Rzut bez trójkątów o zerowej powierzchni UV, geometria i oryginalny BIN zachowane. To nie jest automatyczne rozwijanie złożonych obiektów ani potwierdzenie braku nakładających się wysp. Oryginał bez zmian.";return r;
  }finally{input.delete();if(output!=null)output.delete();}
 }
}
