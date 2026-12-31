package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;
final class WorldPbr068{
 static final String BAD="Nie przygotowałem kopii z materiałem. Podaj trzy lokalne PNG (kolor, normal, ORM), jedną nazwę części modelu GLB i wielkość powtórzenia w cm. Wymagam statycznego GLB, równomiernych prostopadłych UV na tej części, bez ścinania i niejednoznacznych nazw. Oryginały bez zmian.";
 static final String P=GlbPbrBind065.P,G=GlbPbrBind065.G;
 static final Pattern REQ=Pattern.compile("(?iu)(?:nałóż|naloz|przypisz|osadź|osadz)\\s+(?:tekstury\\s+|mapy\\s+materiału\\s+|mapy\\s+materialu\\s+)?(?:PBR\\s+)?(?:basecolor|kolor)\\s+"+P+"\\s+normal\\s+"+P+"\\s+ORM\\s+"+P+"\\s+na\\s+(?:część|czesc|element)\\s+([A-Za-z0-9_-]{1,80})\\s+w\\s+modelu\\s+"+G+"\\s+(?:i\\s+)?(?:powtarzaj|powtórzenie|powtorzenie)\\s+co\\s+([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*cm[?!]?");
 static final int CAP=GlbFit062.CAP;
 static String[] request(String t){Matcher m=REQ.matcher(t.trim());if(!m.matches())return null;String[] s=new String[6];for(int i=0;i<6;i++)s[i]=m.group(i+1);return s;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int idx(Object v)throws Exception{return GlbScene060.idx(v);}
 static int field(JSONObject o,String k,int fallback)throws Exception{return o.has(k)?idx(o.get(k)):fallback;}
 static JSONObject get(JSONArray a,Object i)throws Exception{return a.getJSONObject(idx(i));}
 static class Parsed{JSONObject doc;byte[] bin;Parsed(JSONObject d,byte[] b){doc=d;bin=b;}}
 static Parsed parse(byte[] raw)throws Exception{
  need(raw.length>=28&&raw.length<=CAP);ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);need(h.getInt()==0x46546c67&&h.getInt()==2&&h.getInt()==raw.length);int n=h.getInt();need(h.getInt()==0x4e4f534a&&n>=0&&n<=80000&&n%4==0&&28+n<=raw.length);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);need("2.0".equals(doc.getJSONObject("asset").getString("version"))&&doc.getJSONArray("scenes").length()==1&&field(doc,"scene",0)==0);GlbFit062.check(doc,0);
  ByteBuffer bin=ByteBuffer.wrap(raw,20+n,8).order(ByteOrder.LITTLE_ENDIAN);int len=bin.getInt();need(bin.getInt()==0x004e4942&&len==raw.length-28-n&&len%4==0);return new Parsed(doc,Arrays.copyOfRange(raw,28+n,raw.length));
 }
 static byte[] pack(JSONObject doc,byte[] bin)throws Exception{
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+bin.length;need(total<=CAP&&bin.length%4==0);
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(bin.length).putInt(0x004e4942).put(bin);return out.array();
 }
 static double[][] vecs(JSONObject doc,byte[] buf,Object index,int w)throws Exception{
  JSONObject a=get(doc.getJSONArray("accessors"),index),v=get(doc.getJSONArray("bufferViews"),a.get("bufferView"));int n=idx(a.get("count")),off=field(a,"byteOffset",0),base=field(v,"byteOffset",0),stride=field(v,"byteStride",4*w),length=idx(v.get("byteLength")),bs=idx(doc.getJSONArray("buffers").getJSONObject(0).get("byteLength"));
  need(idx(a.get("componentType"))==5126&&a.getString("type").equals("VEC"+w)&&!a.optBoolean("normalized")&&!a.has("sparse")&&n>=3&&n<=100000&&idx(v.get("buffer"))==0&&off%4==0&&base%4==0&&stride%4==0&&stride>=4*w&&stride<=252&&(long)off+(long)(n-1)*stride+4*w<=length&&(long)base+length<=bs&&bs<=buf.length);
  ByteBuffer b=ByteBuffer.wrap(buf).order(ByteOrder.LITTLE_ENDIAN);double[][] out=new double[n][w];for(int i=0;i<n;i++)for(int k=0;k<w;k++){double x=b.getFloat(base+off+i*stride+k*4);need(Double.isFinite(x)&&Math.abs(x)<10000);out[i][k]=x;}return out;
 }
 static int[] refs(JSONObject doc,byte[] buf,JSONObject p,int n)throws Exception{
  if(!p.has("indices")){int[] o=new int[n];for(int i=0;i<n;i++)o[i]=i;return o;}
  JSONObject a=get(doc.getJSONArray("accessors"),p.get("indices")),v=get(doc.getJSONArray("bufferViews"),a.get("bufferView"));int count=idx(a.get("count")),type=idx(a.get("componentType")),step=type==5121?1:type==5123?2:type==5125?4:0,ao=field(a,"byteOffset",0),vo=field(v,"byteOffset",0),vl=idx(v.get("byteLength")),bs=idx(doc.getJSONArray("buffers").getJSONObject(0).get("byteLength"));
  need(step>0&&a.getString("type").equals("SCALAR")&&!a.optBoolean("normalized")&&!a.has("sparse")&&count>=3&&count<=60000&&idx(v.get("buffer"))==0&&!v.has("byteStride")&&ao%step==0&&vo%step==0&&(long)ao+count*step<=vl&&(long)vo+vl<=bs&&bs<=buf.length);
  ByteBuffer b=ByteBuffer.wrap(buf).order(ByteOrder.LITTLE_ENDIAN);int[] out=new int[count];for(int i=0;i<count;i++){int j=vo+ao+i*step;long val=step==1?b.get(j)&255:step==2?Short.toUnsignedInt(b.getShort(j)):Integer.toUnsignedLong(b.getInt(j));need(val<n);out[i]=(int)val;}return out;
 }
 static class Node{int index;double[] matrix;Node(int i,double[] m){index=i;matrix=m;}}
 static Node nodeWorld(JSONObject doc,String name)throws Exception{
  JSONArray nodes=doc.getJSONArray("nodes");int match=-1;for(int i=0;i<nodes.length();i++)if(name.equals(nodes.getJSONObject(i).optString("name",null))){need(match==-1);match=i;}need(match>=0);
  Set<Integer> seen=new HashSet<>();ArrayDeque<Node> stack=new ArrayDeque<>();JSONArray roots=doc.getJSONArray("scenes").getJSONObject(0).getJSONArray("nodes");for(int i=0;i<roots.length();i++)stack.add(new Node(idx(roots.get(i)),GlbScene060.identity()));
  Node target=null;while(!stack.isEmpty()){Node now=stack.pop();need(seen.add(now.index));JSONObject node=nodes.getJSONObject(now.index);double[] m=GlbScene060.multiply(now.matrix,GlbScene060.matrix(node));if(now.index==match)target=new Node(match,m);JSONArray children=node.optJSONArray("children");if(children!=null)for(int j=0;j<children.length();j++)stack.add(new Node(idx(children.get(j)),m));}
  need(target!=null&&nodes.getJSONObject(match).has("mesh"));return target;
 }
 static double[][] world(double[][] pos,double[] m)throws Exception{double[][] out=new double[pos.length][3];for(int i=0;i<pos.length;i++)for(int a=0;a<3;a++){double t=m[a]*pos[i][0]+m[4+a]*pos[i][1]+m[8+a]*pos[i][2]+m[12+a];need(Double.isFinite(t)&&Math.abs(t)<=1e12);out[i][a]=t;}return out;}
 static double[] metric(double[][] pos,double[][] uv,int[] ids)throws Exception{
  need(ids.length>=3&&ids.length<=60000&&ids.length%3==0);double[] result=null;
  for(int i=0;i<ids.length;i+=3){int a=ids[i],b=ids[i+1],c=ids[i+2];double u=uv[b][0]-uv[a][0],v=uv[b][1]-uv[a][1],s=uv[c][0]-uv[a][0],t=uv[c][1]-uv[a][1],det=u*t-v*s;need(Math.abs(det)>1e-10);
   double sqU=0,sqV=0,dot=0;for(int k=0;k<3;k++){double x=pos[b][k]-pos[a][k],y=pos[c][k]-pos[a][k],du=(t*x-v*y)/det,dv=(u*y-s*x)/det;sqU+=du*du;sqV+=dv*dv;dot+=du*dv;}
   double su=Math.sqrt(sqU),sv=Math.sqrt(sqV);need(su>=.0001&&su<=100&&sv>=.0001&&sv<=100&&Math.abs(dot)<=1e-4*su*sv);
   if(result==null)result=new double[]{su,sv};else need(Math.abs(su-result[0])<=1e-3*result[0]&&Math.abs(sv-result[1])<=1e-3*result[1]);
  }return result;
 }
 static JSONArray arr(double[] p)throws Exception{return GlbFit062.array(p);}
 static boolean samePrefix(JSONArray a,JSONArray b)throws Exception{if(a.length()<b.length())return false;for(int i=0;i<b.length();i++)if(!a.get(i).toString().equals(b.get(i).toString()))return false;return true;}
 static GlbFit062.Result prepare(File cache,byte[] raw,byte[][] maps,String label,double period)throws Exception{
  long total=raw.length;for(byte[] x:maps)total+=x.length;need(period>=.005&&period<=10&&maps.length==3&&total<=CAP);
  Parsed parsed=parse(raw);JSONObject doc=parsed.doc,old=new JSONObject(doc.toString());byte[] prefix=parsed.bin;List<double[][]> before=SceneRender066.scene(cache,raw);
  Node target=nodeWorld(doc,label);JSONArray nodes=doc.getJSONArray("nodes"),meshes=doc.getJSONArray("meshes"),acc=doc.getJSONArray("accessors"),views=doc.getJSONArray("bufferViews");JSONObject node=nodes.getJSONObject(target.index),mesh=new JSONObject(get(meshes,node.get("mesh")).toString());
  JSONArray primitives=mesh.getJSONArray("primitives");need(primitives.length()==1);JSONObject p=primitives.getJSONObject(0),attrs=p.getJSONObject("attributes");need(field(p,"mode",4)==4&&!attrs.has("COLOR_0")&&attrs.has("NORMAL")&&attrs.has("TEXCOORD_0"));
  if(p.has("material"))need(get(doc.getJSONArray("materials"),p.get("material")).optString("alphaMode","OPAQUE").equals("OPAQUE"));
  double[][] pos=vecs(doc,prefix,attrs.get("POSITION"),3),uv=vecs(doc,prefix,attrs.get("TEXCOORD_0"),2);need(pos.length==uv.length);double[][] world=world(pos,target.matrix);int[] ids=refs(doc,prefix,p,pos.length);double[] m=metric(world,uv,ids),scale={m[0]/period,m[1]/period};
  need(scale[0]>=.0001&&scale[0]<=10000&&scale[1]>=.0001&&scale[1]<=10000);
  ByteBuffer uvs=ByteBuffer.allocate(uv.length*8).order(ByteOrder.LITTLE_ENDIAN);for(double[] t:uv)for(int k=0;k<2;k++){float v=(float)(t[k]*scale[k]);need(Float.isFinite(v)&&Math.abs(v)<10000);t[k]=v;uvs.putFloat(v);}
  double[] actual=metric(world,uv,ids);need(Math.abs(actual[0]-period)<=period*.001&&Math.abs(actual[1]-period)<=period*.001);
  ByteArrayOutputStream data=new ByteArrayOutputStream();data.write(prefix);int off=data.size();data.write(uvs.array());
  int vi=views.length();views.put(new JSONObject().put("buffer",0).put("byteOffset",off).put("byteLength",uvs.capacity()).put("target",34962));int ai=acc.length();acc.put(new JSONObject().put("bufferView",vi).put("componentType",5126).put("count",uv.length).put("type","VEC2"));attrs.put("TEXCOORD_0",ai);
  String name="bob_world_pbr_"+target.index;JSONArray mats=GlbPbrBind065.array(doc,"materials");for(int i=0;i<mats.length();i++)need(!name.equals(mats.getJSONObject(i).optString("name")));
  p.put("material",mats.length());mats.put(new JSONObject().put("name",name));node.put("mesh",meshes.length());meshes.put(mesh);doc.getJSONArray("buffers").getJSONObject(0).put("byteLength",data.size());
  JSONArray hashes=new JSONArray();for(byte[] v:maps)hashes.put(ArtifactPhoto.sha(v));
  JSONObject report=new JSONObject().put("source_sha256",ArtifactPhoto.sha(raw)).put("source_bin_sha256",ArtifactPhoto.sha(prefix)).put("node",label).put("node_index",target.index).put("primitive_material",name).put("texture_period_m",period).put("verified_m_per_uv",arr(actual)).put("uv_multiplier",arr(scale)).put("uv_count",uv.length).put("map_sha256",hashes).put("original_geometry_unchanged",true).put("model_invoked",false);
  if(!doc.has("extras"))doc.put("extras",new JSONObject());JSONObject extra=doc.getJSONObject("extras");need(!extra.has("bob_world_pbr068"));extra.put("bob_world_pbr068",report);
  byte[] intermediate=pack(doc,data.toByteArray());GlbFit062.Result bound=GlbPbrBind065.bind(cache,intermediate,maps,name);
  byte[] output=null;JSONObject proof=null;try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(bound.archive))){ZipEntry e;while((e=zip.getNextEntry())!=null){if(e.getName().equals("model.glb"))output=ArtifactPhoto.readBounded(zip,CAP);else if(e.getName().equals("report.json"))proof=new JSONObject(new String(ArtifactPhoto.readBounded(zip,8192),StandardCharsets.UTF_8));zip.closeEntry();}}
  need(output!=null&&proof!=null&&proof.getString("preview").equals("basecolor_uv0"));Parsed end=parse(output);need(end.bin.length>=prefix.length&&Arrays.equals(prefix,Arrays.copyOf(end.bin,prefix.length)));
  need(samePrefix(end.doc.getJSONArray("meshes"),old.getJSONArray("meshes"))&&samePrefix(end.doc.getJSONArray("accessors"),old.getJSONArray("accessors"))&&samePrefix(end.doc.getJSONArray("materials"),old.optJSONArray("materials")==null?new JSONArray():old.getJSONArray("materials")));
  for(int i=0;i<nodes.length();i++)if(i!=target.index)need(end.doc.getJSONArray("nodes").getJSONObject(i).toString().equals(old.getJSONArray("nodes").getJSONObject(i).toString()));
  List<double[][]> after=SceneRender066.scene(cache,output);need(after.size()==before.size());for(int i=0;i<after.size();i++)need(Arrays.deepEquals(before.get(i),after.get(i)));
  JSONObject r=SceneRender066.recipe(output,"threequarter","studio");SceneRender066.checked(output,r);GlbFit062.Result result=new GlbFit062.Result();result.png=bound.png;ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",output);GlbFit062.zip(zip,"render.json",r.toString().getBytes(StandardCharsets.UTF_8));GlbFit062.zip(zip,"preview.png",result.png);}result.archive=bytes.toByteArray();need(result.archive.length<=ArtifactPhoto.MAX_ZIP);
  result.answer=String.format(Locale.ROOT,"Nałożyłem trzy lokalne mapy PBR tylko na część %s. Jedno powtórzenie tekstury zajmuje %.2f cm w rzeczywistych wymiarach modelu; sprawdziłem UV w obu kierunkach. Geometria, pozostałe części i oryginały bez zmian. Podgląd pokazuje rzeczywiste mapowanie koloru, nie pełne PBR. ZIP zawiera zmieniony GLB i gotowe zadanie renderu; w Windows możesz potwierdzić lokalny Blender, by zobaczyć pełny render materiału.",label,period*100);return result;
 }
}
