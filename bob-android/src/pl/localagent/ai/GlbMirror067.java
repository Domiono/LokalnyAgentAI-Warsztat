package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;

final class GlbMirror067 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie odbiłem modelu GLB. Wymagam statycznej samodzielnej siatki z jednym prymitywem trójkątów, gęstych atrybutów float32 (pozycje i normalne), jednej sceny i jednego węzła bez dzieci, prawidłowej transformacji oraz do 20 tys. trójkątów/6 MiB. Oryginał bez zmian.";
 static final Pattern RE=Pattern.compile("(?iu)(?:odbij|skopiuj)\\s+lustrzanie\\s+(?:model\\s+)?GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(?:względem|wzgledem)\\s+(?:lokalnej\\s+)?(?:płaszczyzny|plaszczyzny)\\s+([XYZ])\\s*=\\s*0[?!]?");
 static String[] request(String t){Matcher m=RE.matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2).toUpperCase(Locale.ROOT)}:null;}
 static int idx(Object x)throws Exception{return GlbScene060.idx(x);}
 static int field(JSONObject o,String key,int fallback)throws Exception{return o.has(key)?idx(o.get(key)):fallback;}
 static double det(double[] m){return m[0]*(m[5]*m[10]-m[9]*m[6])-m[4]*(m[1]*m[10]-m[9]*m[2])+m[8]*(m[1]*m[6]-m[5]*m[2]);}
 static class Attribute{String name,type;int width;byte[] data;Attribute(String n,String t,int w,byte[] b){name=n;type=t;width=w;data=b;}}
 static int append(ByteArrayOutputStream data,JSONArray views,byte[] blob,int target)throws Exception{
  while(data.size()%4!=0)data.write(0);int off=data.size();data.write(blob);int i=views.length();views.put(new JSONObject().put("buffer",0).put("byteOffset",off).put("byteLength",blob.length).put("target",target));return i;
 }
 static GlbFit062.Result build(File cache,byte[] raw,String axis)throws Exception{
  int k="XYZ".indexOf(axis);if(axis.length()!=1||k<0||raw.length<28||raw.length>CAP)throw new IOException(BAD);
  ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  if(h.getInt()!=0x46546c67||h.getInt()!=2||h.getInt()!=raw.length)throw new IOException(BAD);
  int n=h.getInt();if(h.getInt()!=0x4e4f534a||n<0||n>80000||n%4!=0||28+n>raw.length)throw new IOException(BAD);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();
  JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);if(!"2.0".equals(doc.getJSONObject("asset").getString("version"))||doc.getJSONArray("scenes").length()!=1||(doc.has("scene")&&idx(doc.get("scene"))!=0))throw new IOException(BAD);GlbFit062.check(doc,0);
  ByteBuffer bh=ByteBuffer.wrap(raw,20+n,8).order(ByteOrder.LITTLE_ENDIAN);if(bh.getInt()!=raw.length-28-n||bh.getInt()!=0x004e4942)throw new IOException(BAD);
  JSONArray nodes=doc.getJSONArray("nodes"),roots=doc.getJSONArray("scenes").getJSONObject(0).getJSONArray("nodes"),meshes=doc.getJSONArray("meshes");
  if(nodes.length()!=1||roots.length()!=1||idx(roots.get(0))!=0||meshes.length()!=1||meshes.getJSONObject(0).getJSONArray("primitives").length()!=1)throw new IOException(BAD);
  JSONObject node=nodes.getJSONObject(0);if((node.has("children")&&node.getJSONArray("children").length()!=0)||idx(node.get("mesh"))!=0)throw new IOException(BAD);
  double[] m=GlbScene060.matrix(node);double determinant=det(m);if(determinant<=1e-8||determinant>=1e8)throw new IOException(BAD);
  File a=File.createTempFile("mirror-source-",".glb",cache),b=null;
  try{
   GlbFit062.write(a,raw);List<double[][]> before=new ArrayList<>(),after=new ArrayList<>();try(FileInputStream in=new FileInputStream(a)){GlbScene060.inspect(in.getChannel(),before);}
   JSONObject primitive=meshes.getJSONObject(0).getJSONArray("primitives").getJSONObject(0),attrs=primitive.getJSONObject("attributes");
   if(!attrs.has("POSITION")||!attrs.has("NORMAL")||attrs.length()<2||attrs.length()>12||field(primitive,"mode",4)!=4)throw new IOException(BAD);
   JSONArray access=doc.getJSONArray("accessors"),views=doc.getJSONArray("bufferViews"),buffers=doc.getJSONArray("buffers");int bs=idx(buffers.getJSONObject(0).get("byteLength"));
   byte[] buf=Arrays.copyOfRange(raw,28+n,raw.length);ByteBuffer input=ByteBuffer.wrap(buf).order(ByteOrder.LITTLE_ENDIAN);
   int count=idx(access.getJSONObject(idx(attrs.get("POSITION"))).get("count"));if(count<3||count>100000)throw new IOException(BAD);
   ArrayList<String> names=new ArrayList<>();Iterator<String> it=attrs.keys();while(it.hasNext())names.add(it.next());Collections.sort(names);
   long estimate=raw.length;for(String name:names)estimate+=(long)GlbIndexExact065.width(name,access.getJSONObject(idx(attrs.get(name))))*count;if(estimate>CAP)throw new IOException(BAD);
   Map<String,Attribute> fields=new LinkedHashMap<>();
   for(String name:names){
    JSONObject acc=access.getJSONObject(idx(attrs.get(name)));int w=GlbIndexExact065.width(name,acc);JSONObject v=views.getJSONObject(idx(acc.get("bufferView")));
    int o=field(acc,"byteOffset",0),off=field(v,"byteOffset",0),size=idx(v.get("byteLength")),stride=field(v,"byteStride",w);long span=(long)(count-1)*stride+w;
    if(idx(acc.get("count"))!=count||idx(v.get("buffer"))!=0||o%4!=0||off%4!=0||stride<w||stride>252||stride%4!=0||o+span>size||(long)off+size>bs)throw new IOException(BAD);
    ByteBuffer out=ByteBuffer.allocate(count*w).order(ByteOrder.LITTLE_ENDIAN);
    for(int j=0;j<count;j++){
     int start=off+o+j*stride;double sq=0;
     for(int d=0;d<w/4;d++){
      float value=input.getFloat(start+d*4);if(!Float.isFinite(value)||Math.abs(value)>10000)throw new IOException(BAD);if(d<3)sq+=value*(double)value;
      if(name.equals("TANGENT")&&d==3&&value!=1&&value!=-1)throw new IOException(BAD);
      boolean mirror=(name.equals("POSITION")||name.equals("NORMAL")||name.equals("TANGENT"))&&d==k||name.equals("TANGENT")&&d==3;
      out.putInt(input.getInt(start+d*4)^(mirror?0x80000000:0));
     }
     if((name.equals("NORMAL")||name.equals("TANGENT"))&&(sq<.98||sq>1.02))throw new IOException(BAD);
    }
    fields.put(name,new Attribute(name,acc.getString("type"),w,out.array()));
   }
   boolean indexed=primitive.has("indices");int[] order;
   if(indexed){
    JSONObject ia=access.getJSONObject(idx(primitive.get("indices"))),v=views.getJSONObject(idx(ia.get("bufferView")));int ct=idx(ia.get("componentType")),step=ct==5121?1:ct==5123?2:ct==5125?4:0;
    int c=idx(ia.get("count")),o=field(ia,"byteOffset",0),off=field(v,"byteOffset",0),size=idx(v.get("byteLength"));
    if(step==0||!"SCALAR".equals(ia.getString("type"))||ia.optBoolean("normalized",false)||ia.has("sparse")||idx(v.get("buffer"))!=0||v.has("byteStride")||c<3||c>60000||c%3!=0||(long)o+(long)c*step>size||(long)off+size>bs||o%step!=0||off%step!=0)throw new IOException(BAD);
    order=new int[c];for(int j=0;j<c;j++){int pos=off+o+j*step;long x=step==1?Byte.toUnsignedInt(input.get(pos)):step==2?Short.toUnsignedInt(input.getShort(pos)):Integer.toUnsignedLong(input.getInt(pos));if(x>=count)throw new IOException(BAD);order[j]=(int)x;}
   }else{order=new int[count];for(int i=0;i<count;i++)order[i]=i;}
   if(order.length!=before.size()*3||order.length%3!=0)throw new IOException(BAD);
   for(int i=0;i<order.length;i+=3){int x=order[i+1];order[i+1]=order[i+2];order[i+2]=x;}
   ByteArrayOutputStream data=new ByteArrayOutputStream();data.write(buf);JSONObject newAttrs=new JSONObject();
   for(Attribute f:fields.values()){
    byte[] payload=f.data;
    if(!indexed){payload=new byte[f.data.length];for(int j=0;j<count;j++)System.arraycopy(f.data,order[j]*f.width,payload,j*f.width,f.width);}
    int vi=append(data,views,payload,34962);JSONObject acc=new JSONObject().put("bufferView",vi).put("componentType",5126).put("count",count).put("type",f.type);
    if(f.name.equals("POSITION")){
     double[] lo={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},hi={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};ByteBuffer p=ByteBuffer.wrap(payload).order(ByteOrder.LITTLE_ENDIAN);
     for(int j=0;j<count;j++)for(int d=0;d<3;d++){double x=p.getFloat();lo[d]=Math.min(lo[d],x);hi[d]=Math.max(hi[d],x);}acc.put("min",GlbFit062.array(lo)).put("max",GlbFit062.array(hi));
    }
    newAttrs.put(f.name,access.length());access.put(acc);
   }
   primitive.put("attributes",newAttrs);
   if(indexed){int step=count<=65535?2:4,min=count,max=0;ByteBuffer ib=ByteBuffer.allocate(order.length*step).order(ByteOrder.LITTLE_ENDIAN);
    for(int x:order){if(step==2)ib.putShort((short)x);else ib.putInt(x);min=Math.min(min,x);max=Math.max(max,x);}
    int vi=append(data,views,ib.array(),34963);primitive.put("indices",access.length());access.put(new JSONObject().put("bufferView",vi).put("componentType",step==2?5123:5125).put("count",order.length).put("type","SCALAR").put("min",new JSONArray().put(min)).put("max",new JSONArray().put(max)));}
   while(data.size()%4!=0)data.write(0);buffers.getJSONObject(0).put("byteLength",data.size());
   byte[] payload=data.toByteArray();if(!Arrays.equals(buf,Arrays.copyOf(payload,buf.length)))throw new IOException(BAD);
   byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-js.length%4)%4,total=28+js.length+pad+payload.length;if(total>CAP)throw new IOException(BAD);
   ByteBuffer packed=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);packed.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+pad).putInt(0x4e4f534a).put(js);for(int i=0;i<pad;i++)packed.put((byte)32);packed.putInt(payload.length).putInt(0x004e4942).put(payload);
   byte[] result=packed.array();b=File.createTempFile("mirror-result-",".glb",cache);GlbFit062.write(b,result);try(FileInputStream in=new FileInputStream(b)){GlbScene060.inspect(in.getChannel(),after);}
   if(after.size()!=before.size())throw new IOException(BAD);ByteBuffer pos=ByteBuffer.wrap(fields.get("POSITION").data).order(ByteOrder.LITTLE_ENDIAN);
   for(int i=0;i<order.length;i++){int j=order[i]*12;double x=pos.getFloat(j),y=pos.getFloat(j+4),z=pos.getFloat(j+8);for(int d=0;d<3;d++)if(Math.abs(m[d]*x+m[4+d]*y+m[8+d]*z+m[12+d]-after.get(i/3)[i%3][d])>1e-7)throw new IOException(BAD);}
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(after,"iso",null);JSONArray namesArr=new JSONArray();for(String name:names)namesArr.put(name);
   JSONObject report=new JSONObject().put("source_sha256",ArtifactPhoto.sha(raw)).put("output_sha256",ArtifactPhoto.sha(result)).put("original_bin_prefix_sha256",ArtifactPhoto.sha(buf)).put("mirror_plane_local",axis+"=0").put("triangles",after.size()).put("indexed_source",indexed).put("attributes",namesArr).put("winding_reversed",true).put("normal_reflected",true).put("tangent_sign_flipped",attrs.has("TANGENT")).put("texture_coordinates_preserved",true).put("notes","Baked local reflection, source transforms and material assets unchanged. No physics or bilateral fit guarantee.");
   ByteArrayOutputStream zip=new ByteArrayOutputStream();try(ZipOutputStream zz=new ZipOutputStream(zip)){GlbFit062.zip(zz,"model.glb",result);GlbFit062.zip(zz,"preview.png",r.png);GlbFit062.zip(zz,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=zip.toByteArray();if(r.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   r.answer="Utworzyłem lustrzaną kopię GLB względem lokalnej płaszczyzny "+axis+"=0: "+after.size()+" trójkątów. Odbiłem pozycje i normalne, odwróciłem kolejność wierzchołków ścian; UV i materiały zachowane. Odbicie zapisane w geometrii, nie w ujemnej skali. Podgląd bez tekstur; oryginał bez zmian.";return r;
  }finally{a.delete();if(b!=null)b.delete();}
 }
}
