package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class UnionModel069 {
 static final String BAD="Nie połączyłem części w jedną bryłę. Potrzebuję bieżącego własnego modelu składającego się z 2–7 połączonych prostokątnych brył bez zaokrągleń, obrotów i przenikania, o jednym wspólnym materiale. Nie zmieniam oryginału ani nie zgaduję utraconych materiałów.";
 static final double EPS=PartEdit067.EPS;
 static final Pattern P=Pattern.compile("(?:polacz|scal) (?:wszystkie )?czesci (?:obecnego |aktualnego )?modelu w jedna (?:szczelna |pelna )?bryle(?:,? usun wewnetrzne sciany)?");
 static boolean request(String text){return P.matcher(NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","")).matches();}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static boolean near(double a,double b){return Math.abs(a-b)<=Math.max(1e-8,Math.abs(b)*1e-6);}
 static class Result{byte[] png,archive;JSONObject evidence;String answer;}
 static Result build(File cache,JSONObject before)throws Exception{
  need(before!=null&&"local_blender".equals(before.optString("kind")));LocalBlender059.bytes(before);String previous=LocalBlender059.revision(before);need(previous!=null);
  JSONObject r=CreativeProtocol.validate(before.getJSONObject("recipe"));JSONArray parts=r.getJSONArray("parts"),ms=r.getJSONArray("materials");int n=parts.length();
  need(Arrays.asList("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic").contains(r.getString("name"))&&n>=2&&n<=7&&ms.length()==1);JSONObject m=ms.getJSONObject(0);String surface=m.getString("texture");need(Arrays.asList("solid","wood","metal","stone","fabric").contains(surface));
  PartEdit067.graph(r);List<double[][]> bounds=new ArrayList<>();List<SolidBoolean067.Op> ops=new ArrayList<>();double expected=0,area=0;int contacts=0;
  for(int i=0;i<n;i++){JSONObject p=parts.getJSONObject(i);need(p.getString("shape").equals("box"));double[][] b=SketchParts060.bounds(p);bounds.add(b);long[] lo=new long[3],size=new long[3];for(int k=0;k<3;k++){lo[k]=Math.round(b[k][0]*10000);long hi=Math.round(b[k][1]*10000);size[k]=hi-lo[k];need(Math.abs(lo[k]/10000.-b[k][0])<EPS&&Math.abs(hi/10000.-b[k][1])<EPS);}ops.add(new SolidBoolean067.Op(true,lo,size));JSONArray sz=p.getJSONArray("size");double w=sz.getDouble(0),d=sz.getDouble(1),h=sz.getDouble(2);expected+=w*d*h;area+=2*(w*d+w*h+d*h);}
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){double[][] a=bounds.get(i),b=bounds.get(j);int zero=0,pos=0;double product=1;for(int k=0;k<3;k++){double v=Math.min(a[k][1],b[k][1])-Math.max(a[k][0],b[k][0]);if(Math.abs(v)<=EPS)zero++;else if(v>EPS){pos++;product*=v;}}if(zero==1&&pos==2){contacts++;area-=2*product;}}
  need(contacts>=1&&area>0);GlbFit062.Result made=SolidBoolean067.build(cache,ops);Map<String,byte[]> entries=SceneHostCompiler068.archive(made.archive,true);byte[] raw=entries.get("model.glb");JSONObject report=new JSONObject(new String(entries.get("report.json"),StandardCharsets.UTF_8));
  int length=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN).getInt(12);JSONObject doc=new JSONObject(new String(raw,20,length,StandardCharsets.UTF_8));byte[] bin=Arrays.copyOfRange(raw,28+length,raw.length);int count=doc.getJSONArray("accessors").getJSONObject(0).getInt("count");need(bin.length==count*32&&count%3==0);
  ByteBuffer data=ByteBuffer.wrap(bin).order(ByteOrder.LITTLE_ENDIAN);double[] period=SketchGlb060.period(surface);double totalArea=0,vol=0;
  for(int i=0;i<count;i+=3){double[][] xyz=new double[3][3];for(int j=0;j<3;j++){int off=(i+j)*32;double[] p=new double[3],normal=new double[3];for(int k=0;k<3;k++){p[k]=data.getFloat(off+4*k);normal[k]=data.getFloat(off+12+4*k);}xyz[j]=p;int k=0;for(int a=1;a<3;a++)if(Math.abs(normal[a])>Math.abs(normal[k]))k=a;need(Math.abs(normal[k])>.999999);for(int a=0;a<3;a++)if(a!=k)need(Math.abs(normal[a])<EPS);int a=(k+1)%3,b=(k+2)%3;data.putFloat(off+24,(float)(p[a]/period[0]));data.putFloat(off+28,(float)(p[b]/period[1]*(normal[k]>0?1:-1)));}
   double[] a=xyz[0],b=xyz[1],c=xyz[2],ab={b[0]-a[0],b[1]-a[1],b[2]-a[2]},ac={c[0]-a[0],c[1]-a[1],c[2]-a[2]},cross=GlbLathe063.cross(ab,ac);totalArea+=Math.sqrt(cross[0]*cross[0]+cross[1]*cross[1]+cross[2]*cross[2])/2;double[] v=GlbLathe063.cross(b,c);vol+=(a[0]*v[0]+a[1]*v[1]+a[2]*v[2])/6;
  }need(near(totalArea,area)&&near(vol,expected));
  JSONArray color=new JSONArray(m.getJSONArray("color").toString()).put(1);JSONObject pbr=new JSONObject().put("baseColorFactor",color).put("metallicFactor",m.getDouble("metallic")).put("roughnessFactor",m.getDouble("roughness"));Object hash=JSONObject.NULL;
  if(!surface.equals("solid")){byte[] image=SketchGlb060.texture(m);hash=ArtifactPhoto.sha(image);int off=bin.length;bin=Arrays.copyOf(bin,off+image.length);System.arraycopy(image,0,bin,off,image.length);doc.getJSONArray("bufferViews").put(new JSONObject().put("buffer",0).put("byteOffset",off).put("byteLength",image.length));doc.put("images",new JSONArray().put(new JSONObject().put("bufferView",1).put("mimeType","image/png"))).put("textures",new JSONArray().put(new JSONObject().put("source",0)));pbr.put("baseColorFactor",new JSONArray().put(1).put(1).put(1).put(1)).put("baseColorTexture",new JSONObject().put("index",0));}
  doc.put("materials",new JSONArray().put(new JSONObject().put("name",m.getString("id")).put("pbrMetallicRoughness",pbr)));doc.getJSONArray("nodes").getJSONObject(0).put("name","polaczona_bryla");doc.getJSONArray("buffers").getJSONObject(0).put("byteLength",bin.length);bin=Arrays.copyOf(bin,(bin.length+3)&~3);byte[] glb=GlbPrune068.pack(doc,bin);File file=File.createTempFile("union069-",".glb",cache);
  try{GlbFit062.write(file,glb);GlbScene060.Metrics metrics=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(file)){GlbScene060.inspect(in.getChannel(),null,null,metrics);}need(metrics.triangles==report.getInt("triangles"));JSONArray dims=report.getJSONArray("dimensions_m");for(int k=0;k<3;k++)need(near(metrics.dims[k],dims.getDouble(k)));}finally{file.delete();}
  report.put("source_parts",n).put("source_triangles",n*12).put("source_contact_pairs",contacts).put("source_volume_m3",expected).put("exterior_area_m2",totalArea).put("source_expected_area_m2",area).put("material",m.getString("id")).put("texture_sha256",hash).put("uv","world_planar").put("preview","geometry_only").put("geometric_watertight",true).put("source_recipe_sha256",ArtifactPhoto.sha(r.toString().getBytes(StandardCharsets.UTF_8)));
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",glb);GlbFit062.zip(zip,"preview.png",made.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
  Result result=new Result();result.png=made.png;result.archive=bytes.toByteArray();SceneHostCompiler068.verify(cache,result.archive,true);result.evidence=new JSONObject().put("kind","local_chat_history").put("union_model069",new JSONObject().put("source_revision",previous).put("artifact_sha256",ArtifactPhoto.sha(result.archive)).put("model_invoked",false));
  result.answer=String.format(Locale.ROOT,"Połączyłem %d części w jedną geometrycznie szczelną bryłę, bez wewnętrznych ścian styku. Objętość %.4f m³, zachowany wspólny materiał; UV wyliczone na nowo. To podgląd geometrii, nie render materiału. GLB ma %d trójkątów; to nowa kopia, nie gwarancja zmniejszenia liczby trójkątów. Oryginał bez zmian.",n,report.getDouble("volume_m3"),report.getInt("triangles"));return result;
 }
}
