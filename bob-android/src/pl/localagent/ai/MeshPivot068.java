package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class MeshPivot068{
 static final String BAD="Nie poprawiłem punktu obrotu. Wymagam jednego nazwanego elementu siatki bez dzieci w statycznym GLB, poprawnych osadzonych obrazów, trójkątów bez zerowej powierzchni i dokładnego punktu na lokalnym obrysie. Oryginał bez zmian.";
 static final String SAME="Punkt obrotu tej części jest już w wybranym miejscu. Nie utworzyłem kopii ani nie zmieniłem oryginału.";
 static final Pattern R=Pattern.compile("(?iu)(?:ustaw|przenieś|przenies|popraw)\\s+(?:punkt\\s+obrotu|punkt\\s+zaczepienia|pivot)\\s+(?:części|czesci|elementu)\\s+([A-Za-z0-9_-]{1,80})\\s+w\\s+modelu\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(?:na|w)\\s+(?:lokalnym?\\s+|lokalnej\\s+)?(środek podstawy|srodek podstawy|środku podstawy|srodku podstawy|środek góry|srodek gory|lewą krawędź|lewa krawedz|prawą krawędź|prawa krawedz|środek|srodek)[?!]?");
 static String[] request(String t){Matcher m=R.matcher(t.trim());if(!m.matches())return null;String mode;
  switch(NaturalChat.fold(m.group(3))){case "srodek podstawy":case "srodku podstawy":mode="bottom";break;case "srodek gory":mode="top";break;case "lewa krawedz":mode="left";break;case "prawa krawedz":mode="right";break;case "srodek":mode="center";break;default:return null;}
  return new String[]{m.group(1),m.group(2),mode};
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int idx(Object v)throws Exception{return GlbScene060.idx(v);}
 static double det(double[] m){return m[0]*(m[5]*m[10]-m[9]*m[6])-m[4]*(m[1]*m[10]-m[9]*m[2])+m[8]*(m[1]*m[6]-m[5]*m[2]);}
 static double[] point(double[] m,double[] p)throws Exception{double[] v=new double[3];for(int i=0;i<3;i++){v[i]=m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i];need(Double.isFinite(v[i])&&Math.abs(v[i])<=1e12);}return v;}
 static void audit(List<double[][]> tris)throws Exception{need(tris.size()>=1&&tris.size()<=20000);for(double[][] t:tris){double[] v=GlbLathe063.cross(GlbLathe063.sub(t[1],t[0]),GlbLathe063.sub(t[2],t[0]));need(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]>1e-24);}}
 static double[] delta(double[] low,double[] high,String mode)throws Exception{
  need(Arrays.asList("bottom","top","left","right","center").contains(mode));double[] d=new double[3];for(int i=0;i<3;i++)d[i]=(low[i]+high[i])/2;
  if(mode.equals("left"))d[0]=low[0];if(mode.equals("right"))d[0]=high[0];if(mode.equals("bottom"))d[1]=low[1];if(mode.equals("top"))d[1]=high[1];return d;
 }
 static GlbFit062.Result build(File cache,byte[] raw,String label,String mode)throws Exception{
  WorldPbr068.Parsed parsed=WorldPbr068.parse(raw);JSONObject doc=parsed.doc,old=new JSONObject(doc.toString());byte[] prefix=parsed.bin;List<double[][]> before=SceneRender066.scene(cache,raw);audit(before);
  WorldPbr068.Node target=WorldPbr068.nodeWorld(doc,label);JSONArray nodes=doc.getJSONArray("nodes"),meshes=doc.getJSONArray("meshes"),acc=doc.getJSONArray("accessors"),views=doc.getJSONArray("bufferViews");JSONObject node=nodes.getJSONObject(target.index);JSONArray children=node.optJSONArray("children");need(children==null||children.length()==0);
  double[] local=GlbScene060.matrix(node);need(Math.abs(det(local))>1e-8&&Math.abs(det(local))<1e8);JSONObject mesh=new JSONObject(WorldPbr068.get(meshes,node.get("mesh")).toString());JSONArray primitives=mesh.getJSONArray("primitives");need(primitives.length()>=1&&primitives.length()<=16);
  Map<Integer,double[][]> positions=new LinkedHashMap<>();double[] low={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},high={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};int samples=0;
  for(int i=0;i<primitives.length();i++){JSONObject p=primitives.getJSONObject(i),attrs=p.getJSONObject("attributes");need(WorldPbr068.field(p,"mode",4)==4);int ai=idx(attrs.get("POSITION"));
   if(!positions.containsKey(ai))positions.put(ai,WorldPbr068.vecs(doc,prefix,ai,3));double[][] pts=positions.get(ai);int[] ids=WorldPbr068.refs(doc,prefix,p,pts.length);need(ids.length%3==0);
   Set<Integer> distinct=new HashSet<>();for(int j:ids)distinct.add(j);samples+=distinct.size();need(samples<=200000);for(int j:distinct)for(int k=0;k<3;k++){low[k]=Math.min(low[k],pts[j][k]);high[k]=Math.max(high[k],pts[j][k]);}
  }
  double[] d=delta(low,high,mode);if(Math.max(Math.abs(d[0]),Math.max(Math.abs(d[1]),Math.abs(d[2])))<1e-7)return null;
  ByteArrayOutputStream data=new ByteArrayOutputStream();data.write(prefix);Map<Integer,Integer> mapped=new HashMap<>();
  for(Map.Entry<Integer,double[][]> entry:positions.entrySet()){
   double[][] pts=entry.getValue();ByteBuffer b=ByteBuffer.allocate(pts.length*12).order(ByteOrder.LITTLE_ENDIAN);double[] lo={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},hi={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};
   for(double[] p:pts)for(int k=0;k<3;k++){float v=(float)(p[k]-d[k]);need(Float.isFinite(v));lo[k]=Math.min(lo[k],v);hi[k]=Math.max(hi[k],v);b.putFloat(v);}
   int off=data.size();data.write(b.array());int vi=views.length();views.put(new JSONObject().put("buffer",0).put("byteOffset",off).put("byteLength",b.capacity()).put("target",34962));int ai=acc.length();acc.put(new JSONObject().put("bufferView",vi).put("componentType",5126).put("count",pts.length).put("type","VEC3").put("min",GlbFit062.array(lo)).put("max",GlbFit062.array(hi)));mapped.put(entry.getKey(),ai);
  }
  for(int i=0;i<primitives.length();i++){JSONObject attrs=primitives.getJSONObject(i).getJSONObject("attributes");attrs.put("POSITION",mapped.get(idx(attrs.get("POSITION"))));}
  double[] trans=point(local,d);if(node.has("matrix")){double[] m=local.clone();System.arraycopy(trans,0,m,12,3);node.put("matrix",GlbFit062.array(m));}else node.put("translation",GlbFit062.array(trans));
  node.put("mesh",meshes.length());meshes.put(mesh);doc.getJSONArray("buffers").getJSONObject(0).put("byteLength",data.size());
  byte[] out=WorldPbr068.pack(doc,data.toByteArray());List<double[][]> after=SceneRender066.scene(cache,out);audit(after);need(after.size()==before.size());double err=0;for(int i=0;i<after.size();i++)for(int j=0;j<3;j++)for(int k=0;k<3;k++)err=Math.max(err,Math.abs(after.get(i)[j][k]-before.get(i)[j][k]));need(err<=1e-5);
  WorldPbr068.Parsed end=WorldPbr068.parse(out);need(end.bin.length>=prefix.length&&Arrays.equals(prefix,Arrays.copyOf(end.bin,prefix.length)));
  need(WorldPbr068.samePrefix(end.doc.getJSONArray("meshes"),old.getJSONArray("meshes"))&&WorldPbr068.samePrefix(end.doc.getJSONArray("accessors"),old.getJSONArray("accessors")));
  for(String k:new String[]{"materials","images","textures","samplers","scenes"})need(Objects.equals(end.doc.opt(k)==null?null:end.doc.opt(k).toString(),old.opt(k)==null?null:old.opt(k).toString()));
  for(int i=0;i<nodes.length();i++)if(i!=target.index)need(end.doc.getJSONArray("nodes").getJSONObject(i).toString().equals(old.getJSONArray("nodes").getJSONObject(i).toString()));
  WorldPbr068.Node nw=WorldPbr068.nodeWorld(end.doc,label);double[] desired=point(target.matrix,d),actual=point(nw.matrix,new double[]{0,0,0});for(int k=0;k<3;k++)need(Math.abs(desired[k]-actual[k])<=1e-8);
  JSONArray originalP=old.getJSONArray("meshes").getJSONObject(idx(old.getJSONArray("nodes").getJSONObject(target.index).get("mesh"))).getJSONArray("primitives");
  for(int i=0;i<primitives.length();i++){JSONObject a=new JSONObject(originalP.getJSONObject(i).toString()),b=new JSONObject(primitives.getJSONObject(i).toString());a.getJSONObject("attributes").remove("POSITION");b.getJSONObject("attributes").remove("POSITION");need(a.toString().equals(b.toString()));}
  double[] mn={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},mx={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY},newLo=new double[3],newHi=new double[3],dims=new double[3];
  for(double[][] t:after)for(double[] p:t)for(int k=0;k<3;k++){mn[k]=Math.min(mn[k],p[k]);mx[k]=Math.max(mx[k],p[k]);}
  for(int i=0;i<3;i++){dims[i]=mx[i]-mn[i];newLo[i]=low[i]-d[i];newHi[i]=high[i]-d[i];}
  JSONArray ims=end.doc.optJSONArray("images");int images=ims==null?0:ims.length();
  JSONObject report=new JSONObject().put("node",label).put("mode_local",mode).put("old_pivot_world_m",GlbFit062.array(point(target.matrix,new double[]{0,0,0}))).put("new_pivot_world_m",GlbFit062.array(actual)).put("local_shift_m",GlbFit062.array(d)).put("original_bounds_local",new JSONArray().put(GlbFit062.array(low)).put(GlbFit062.array(high))).put("new_bounds_local",new JSONArray().put(GlbFit062.array(newLo)).put(GlbFit062.array(newHi))).put("max_world_geometry_error_m",err).put("dimensions_m",GlbFit062.array(dims)).put("triangles",after.size()).put("degenerate_triangles",0).put("embedded_images",images).put("source_sha256",ArtifactPhoto.sha(raw)).put("output_sha256",ArtifactPhoto.sha(out)).put("source_bin_sha256",ArtifactPhoto.sha(prefix)).put("other_nodes_unchanged",true).put("model_invoked",false);
  GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(after,"iso",null);ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",out);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}r.archive=bytes.toByteArray();
  r.answer=String.format(Locale.ROOT,"Poprawiłem punkt obrotu tylko części %s: nowy punkt świata X/Y/Z %.3f/%.3f/%.3f m. Pozycje widocznej geometrii zachowane z maksymalną różnicą %.4f mm, %d trójkątów bez zerowej powierzchni, %d osadzonych obrazów sprawdzonych. Pozostałe części, materiały i oryginał bez zmian. Rzeczywisty GLB i pomiar w ZIP; lokalny podgląd geometrii, bez testu działania gry.",label,actual[0],actual[1],actual[2],err*1000,after.size(),images);return r;
 }
}
