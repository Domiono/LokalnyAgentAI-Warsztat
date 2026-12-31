package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.charset.*;
import java.nio.*;
import org.json.*;
final class DynamicCollision068{
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie przygotowałem ruchomej kolizji. Wymagam statycznego samodzielnego GLB do 6 MiB, rozłącznych zamkniętych wypukłych części, bez otworów, przecięć i zdegenerowanych powierzchni. Masa 1–500 kg. Nie zastępuję wklęsłych części bryłą z wypełnionymi otworami. Oryginał bez zmian.";
 static final Pattern P=Pattern.compile("(?iu)(?:utwórz|utworz|zbuduj|wygeneruj|zrób|zrob)\\s+(?:ruchomą|ruchoma|dynamiczną|dynamiczna|wypukłą|wypukla)\\s+kolizj[ęe]\\s+(?:do\\s+)?Godot\\s+(?:z|dla)\\s+(?:GLB\\s+)?([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(?:masa|o masie)\\s+(\\d{1,3}(?:[.,]\\d{1,2})?)\\s*kg[?!]?");
 static class Cmd{String path;double mass;}
 static Cmd request(String text){Matcher m=P.matcher(text.trim());if(!m.matches())return null;Cmd c=new Cmd();c.path=m.group(1);c.mass=Double.parseDouble(m.group(2).replace(',','.'));return c;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double dot(double[] a,double[] b){return GlbPreview060.dot(a,b);}
 static double[] sub(double[] a,double[] b){return GlbPreview060.sub(a,b);}
 static double[] cross(double[] a,double[] b){return GlbPreview060.cross(a,b);}
 static class Group{List<double[]> points=new ArrayList<>();int faces;double volume,worst;double[] lo={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},hi={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};}
 static List<Group> components(List<double[][]> tris)throws Exception{
  need(tris.size()>=4&&tris.size()<=3000);List<double[]> points=new ArrayList<>();Map<String,Integer> index=new HashMap<>();List<int[]> faces=new ArrayList<>();Map<Long,List<int[]>> edges=new HashMap<>();
  for(double[][] tri:tris){int[] vs=new int[3];for(int i=0;i<3;i++){double[] p=new double[3];StringBuilder key=new StringBuilder();for(int k=0;k<3;k++){p[k]=(float)tri[i][k];if(p[k]==0)p[k]=0;key.append(Math.floor(p[k]*1e6+.5)).append(',');}String id=key.toString();if(!index.containsKey(id)){index.put(id,points.size());points.add(p);}int j=index.get(id);for(int k=0;k<3;k++)need(Math.abs(p[k]-points.get(j)[k])<=1e-6);vs[i]=j;}
   need(vs[0]!=vs[1]&&vs[0]!=vs[2]&&vs[1]!=vs[2]);int j=faces.size();faces.add(vs);for(int i=0;i<3;i++){int x=vs[i],y=vs[(i+1)%3];long key=((long)Math.min(x,y)<<32)|Math.max(x,y);edges.computeIfAbsent(key,k->new ArrayList<>()).add(new int[]{j,x,y});}}
  List<List<Integer>> adj=new ArrayList<>();for(int i=0;i<faces.size();i++)adj.add(new ArrayList<>());
  for(List<int[]> r:edges.values()){need(r.size()==2);int[] a=r.get(0),b=r.get(1);need(a[1]==b[2]&&a[2]==b[1]);adj.get(a[0]).add(b[0]);adj.get(b[0]).add(a[0]);}
  boolean[] seen=new boolean[faces.size()];List<Group> groups=new ArrayList<>();int total=0;
  for(int i=0;i<faces.size();i++){if(seen[i])continue;Deque<Integer> stack=new ArrayDeque<>();List<Integer> group=new ArrayList<>();TreeSet<Integer> ids=new TreeSet<>();stack.push(i);seen[i]=true;
   while(!stack.isEmpty()){int j=stack.pop();group.add(j);for(int v:faces.get(j))ids.add(v);for(int k:adj.get(j))if(!seen[k]){seen[k]=true;stack.push(k);}}
   need(ids.size()>=4&&ids.size()<=512&&group.size()<=1024);Group g=new Group();g.faces=group.size();double[] center={0,0,0};
   for(int id:ids){double[] p=points.get(id);g.points.add(p);for(int k=0;k<3;k++){g.lo[k]=Math.min(g.lo[k],p[k]);g.hi[k]=Math.max(g.hi[k],p[k]);center[k]+=p[k];}}
   for(int k=0;k<3;k++)center[k]/=ids.size();double[] dims=sub(g.hi,g.lo);double d=Math.sqrt(dot(dims,dims));need(d>=.001&&d<=100);double tol=Math.max(1e-7,d*2e-6);
   // Stable order keeps numeric accumulation independent of hash adjacency order.
   Collections.sort(group);
   for(int k:group){int[] face=faces.get(k);double[] a=points.get(face[0]),b=points.get(face[1]),c=points.get(face[2]),n=cross(sub(b,a),sub(c,a));double length=Math.sqrt(dot(n,n));need(length>Math.max(1e-16,d*d*1e-10));need(dot(n,sub(center,a))/length<-tol);
    double dist=Double.NEGATIVE_INFINITY;for(double[] v:g.points)dist=Math.max(dist,dot(n,sub(v,a))/length);need(dist<=tol);g.worst=Math.max(g.worst,dist);g.volume+=dot(sub(a,center),cross(sub(b,center),sub(c,center)))/6;}
   need(g.volume>d*d*d*1e-9);for(Group h:groups){boolean separate=false;for(int k=0;k<3;k++)if(g.hi[k]<=h.lo[k]+1e-7||h.hi[k]<=g.lo[k]+1e-7)separate=true;need(separate);}groups.add(g);total+=g.points.size();}
  need(groups.size()>=1&&groups.size()<=24&&total<=1500);return groups;
 }
 static GlbFit062.Result build(File cache,byte[] raw,double mass)throws Exception{
  need(mass>=1&&mass<=500);List<double[][]> tris=SceneRender066.scene(cache,raw);int n=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN).getInt(12);JSONObject source=new JSONObject(new String(raw,20,n,StandardCharsets.UTF_8));for(String kind:new String[]{"nodes","meshes"}){JSONArray list=source.getJSONArray(kind);for(int i=0;i<list.length();i++){String name=list.getJSONObject(i).optString("name","");need(!name.matches("(?i).*[-_ ](?:col|convcol|colonly|convcolonly|rigid|navmesh|occluder|noimp|nocol|vehicle|wheel)$"));}}List<Group> groups=components(tris);
  double[] low={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},high={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};
  for(double[][] t:tris)for(double[] p:t)for(int k=0;k<3;k++){need(Math.abs(p[k])<=100);low[k]=Math.min(low[k],p[k]);high[k]=Math.max(high[k],p[k]);}
  StringBuilder text=new StringBuilder("[gd_scene load_steps="+(groups.size()+2)+" format=3]\n\n[ext_resource type=\"PackedScene\" path=\"model.glb\" id=\"1_visual\"]\n\n");
  JSONArray reports=new JSONArray();for(int i=0;i<groups.size();i++){Group g=groups.get(i);text.append("[sub_resource type=\"ConvexPolygonShape3D\" id=\"Convex_").append(i).append("\"]\npoints = PackedVector3Array(");boolean first=true;for(double[] p:g.points)for(double v:p){if(!first)text.append(", ");first=false;text.append(Float.toString((float)v));}text.append(")\n\n");
   reports.put(new JSONObject().put("points",g.points.size()).put("faces",g.faces).put("volume_m3",g.volume).put("bounds_m",new JSONArray().put(GlbFit062.array(g.lo)).put(GlbFit062.array(g.hi))).put("max_plane_error_m",g.worst));}
  text.append("[node name=\"BobDynamicProp\" type=\"RigidBody3D\"]\nmass = ").append(Double.toString(mass)).append("\n\n[node name=\"Visual\" parent=\".\" instance=ExtResource(\"1_visual\")]\n\n");
  for(int i=0;i<groups.size();i++)text.append("[node name=\"Collision_").append(i).append("\" type=\"CollisionShape3D\" parent=\".\"]\nshape = SubResource(\"Convex_").append(i).append("\")\n\n");
  JSONObject report=new JSONObject().put("source_sha256",ArtifactPhoto.sha(raw)).put("triangles",tris.size()).put("mass_kg",mass).put("dimensions_m",GlbFit062.array(sub(high,low))).put("components",reports).put("convex_only",true).put("visual_glb_unchanged",true).put("collision_scene","dynamic_prop.tscn").put("weld_tolerance_m",1e-6).put("physics_measured",false);
  GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(tris,"iso",null);ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"dynamic_prop.tscn",text.toString().getBytes(StandardCharsets.UTF_8));GlbFit062.zip(zip,"model.glb",raw);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
  r.archive=bytes.toByteArray();need(r.archive.length<=ArtifactPhoto.MAX_ZIP);r.answer="Przygotowałem ruchomy obiekt do Godot 4: RigidBody3D, masa "+mass+" kg i "+groups.size()+" oddzielnych wypukłych kolizji. Sprawdziłem zamknięcie i wypukłość rzeczywistych "+tris.size()+" trójkątów. W ZIP jest dynamic_prop.tscn i oryginalny model.glb; wypakuj je razem do jednego folderu projektu Godot. Podgląd geometrii, symulacji gry jeszcze nie mierzyłem. Oryginał bez zmian.";return r;
 }
}
