package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Model-free source facts → typed local goal → actual verified GLB. No arbitrary code or remote tool. */
final class SceneHostCompiler068 {
 static final String BAD="Nie przygotowałem zweryfikowanego lokalnego modelu. Opisz jeden prosty model 3D, każdą część lub wycięcie osobnym zdaniem, z wymiarami, kolorem i położeniem. Nie zgaduję brakujących danych; oryginalnych plików nie zmieniam.";
 static final Pattern N=Pattern.compile("(?<![a-z0-9])(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)(?![a-z0-9])");
 static final String[] COUNT_WORDS={"dwa","dwie","trzy","cztery","piec","szesc","siedem","osiem"};static final int[] COUNTS={2,2,3,4,5,6,7,8};
 static final String[] SHAPE={"bryla","walec","kula","stozek"},SHAPE_PAT={"\\b(?:prostopadloscian\\w*|plyt\\w*|des[kc]\\w*|bryl\\w*|szescian\\w*|nog[aię]\\w*|podstawe)\\b","\\bwal(?:ec|c\\w*)\\b","\\bkul\\w*\\b","\\bstoz\\w*\\b"};
 static final String[] COLOR={"biala","czarna","szara","czerwona","niebieska","zielona","brazowa","zolta"},COLOR_PAT={"\\bbial","\\bczarn","\\bszar","\\bczerwon","\\bniebiesk","\\bzielon","\\bbrazow","\\bzolt"};
 static final String[] MAT={"wood","metal","stone","fabric"},MAT_PAT={"drewn|dab|deb|sosn","metal|stal|alumini","kamien|granit","tkanin"};
 static final Pattern UNSUPPORTED=Pattern.compile("\\b(?:nie|bez|napis\\w*|tekst\\w*|logo|zaokragl\\w*|ukos\\w*|pochyl\\w*|obrot\\w*|zdjec\\w*|fotoreal\\w*|film\\w*|animac\\w*|kod\\w*|program\\w*|github\\w*|bajk\\w*|pistolet\\w*|bron\\w*|karabin\\w*|rakiet\\w*|missile\\w*|dron\\w*|amunicj\\w*|trojkat\\w*|wielokat\\w*|okragl\\w*|wypukl\\w*|wklesl\\w*|falist\\w*|krzywiz\\w*|naciec\\w*|skos\\w*|szkl\\w*|plastik\\w*|gum\\w*|ceramik\\w*|skor\\w*|marmur\\w*|matow\\w*|polysk\\w*|blyszcz\\w*|przezroczyst\\w*|przeswit\\w*|tekstur\\w*|napisz|wyslij|opublikuj|usun|nadpisz|kup|pobierz|przeslij|uruchom|obok|na brzegu|na krawedzi|po jednej stronie)\\b|https?://");
 static final Pattern HEAD=Pattern.compile("^(?:chce|chcialbym|chcialabym|potrzebuje|zamawiam|zrob|zbuduj|stworz|przygotuj|wymodeluj)\\b");
 static final Pattern GOAL=Pattern.compile("\\b(?:model\\w*|bryl\\w*)\\b.*\\b3d\\b");
 static final Pattern CUT=Pattern.compile("\\b(?:wytnij|wyciecie|odejmij|wydraz|wybierz|wneke|otwor)\\b");
 static final Pattern CSG=Pattern.compile("\\b(?:wytnij|wyciecie|wneke|otwor|odejmij|wydraz)\\b");
 static boolean cue(String t,String p){return Pattern.compile(p).matcher(t).find();}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String fold(String t){return NaturalChat.fold(t).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");}
 static String[] clauses(String t){return fold(t).split("\\.(?=\\s|$)\\s*|;\\s*");}
 static double num(String s){return Double.parseDouble(s.replace(',','.'));}
 static String fmt(double v){return java.math.BigDecimal.valueOf(v).stripTrailingZeros().toPlainString();}
 static String unique(String[] names,String[] patterns,String t,boolean refuseAmbiguous)throws Exception{
  String out=null;int n=0;for(int i=0;i<names.length;i++)if(cue(t,patterns[i])){out=names[i];n++;}
  if(refuseAmbiguous)need(n<=1);return n==1?out:null;
 }
 static class Row{
  int id;String text,label,shape,color,surface;List<Double> numbers=new ArrayList<>();Set<Integer> used=new HashSet<>();
  int slot(double x)throws Exception{for(int i=0;i<numbers.size();i++)if(!used.contains(i)&&numbers.get(i)==x){used.add(i);return i+1;}throw new IOException(BAD);}
  void complete()throws Exception{need(used.size()==numbers.size());}
 }
 static class Plan{
  String text,sourceSha;boolean csg;List<Row> rows=new ArrayList<>();List<NaturalComposition066.Row> assembly=new ArrayList<>();List<SolidBoolean067.Op> solid=new ArrayList<>();
  // Canonical data rows, also used without JSON in the actual JVM parity fixture.
  List<String> canonical=new ArrayList<>();boolean bad;
 }
 static Plan request(String text){
  if(text==null||text.length()>1200)return null;String[] lines=clauses(text);if(lines.length<3||!HEAD.matcher(lines[0]).find()||!GOAL.matcher(lines[0]).find())return null;
  // Exact legacy grammar owns valid and invalid commands; generic goals never intercept them.
  if(AbsoluteModel064.request(text)!=null||RelationalModel065.request(text)!=null||CompositionModel066.request(text)!=null)return null;
  List<NaturalComposition066.Row> old=NaturalComposition066.request(text);List<SolidBoolean067.Op> oldCsg=SolidBoolean067.request(text);
  if(old!=null&&!old.isEmpty()||oldCsg!=null&&!oldCsg.isEmpty())return null;
  try{return compile(text);}catch(Exception e){if(old!=null||oldCsg!=null)return null;Plan p=new Plan();p.bad=true;return p;}
 }
 static double field(Row r,String pat)throws Exception{Matcher m=Pattern.compile(pat).matcher(r.text);need(m.find());return num(m.group(1));}
 static Double typed(Row r,String k){Matcher q=Pattern.compile("\\b(?:"+k+")\\w*\\s*(?::|=|na)?\\s*(-?\\d+(?:[.,]\\d+)?)\\s*cm\\b").matcher(r.text);if(q.find())return num(q.group(1));q=Pattern.compile("(-?\\d+(?:[.,]\\d+)?)\\s*cm\\s+(?:"+k+")\\w*\\b").matcher(r.text);return q.find()?num(q.group(1)):null;}
 static double[] dims(Row r)throws Exception{
  Double w=typed(r,"szerok"),d=typed(r,"glebok"),h=typed(r,"wysok|grub");if(w!=null&&d!=null&&h!=null)return new double[]{w,d,h};
  Matcher q=Pattern.compile("(\\d+(?:[.,]\\d+)?)\\s*(?:x|×|na)\\s*(\\d+(?:[.,]\\d+)?)\\s*(?:x|×|na)\\s*(\\d+(?:[.,]\\d+)?)\\s*cm").matcher(r.text);if(q.find())return new double[]{num(q.group(1)),num(q.group(2)),num(q.group(3))};
  Double diameter=typed(r,"srednic");if(diameter!=null&&Arrays.asList("walec","stozek").contains(r.shape)&&h!=null)return new double[]{diameter,diameter,h};if(diameter!=null&&"kula".equals(r.shape))return new double[]{diameter,diameter,diameter};throw new IOException(BAD);
 }
 static String relation(String t)throws Exception{
  if(cue(t,"\\b(?:nad podlog|nad ziem|od podlog|od ziem)"))return "raised";
  if(cue(t,"\\b(?:na podlodze|na ziemi|na posadzce|przy podlozu)\\b"))return "ground";
  if(cue(t,"\\b(?:naroznik|rog)\\w*")&&cue(t,"\\bpod\\b"))return "legs";
  if(cue(t,"\\b(?:okreg|kolo)\\w*"))return "ring";
  if(cue(t,"\\b(?:rzed|szereg)\\w*"))return "row";
  if(cue(t,"\\b(?:na obu|na dwoch)\\b"))return "bridge";
  if(cue(t,"\\b(?:po lewej i prawej|z przodu i z tylu)\\b"))return "pair";
  if(cue(t,"\\bna\\b"))return "top";
  throw new IOException(BAD);
 }
 static String axis(Row r)throws Exception{if(cue(r.text,"\\b(?:wzdluz glebokosci|osi y|z przodu i z tylu)\\b"))return "y";if(cue(r.text,"\\b(?:wzdluz szerokosci|osi x|po lewej i prawej)\\b"))return "x";throw new IOException(BAD);}
 static int count(Row r){int n=0,value=1;for(int i=0;i<COUNT_WORDS.length;i++)if(cue(r.text,"\\b"+COUNT_WORDS[i]+"\\b")){n++;value=COUNTS[i];}return n==1?value:1;}
 static String reference(Row r,List<Row> prior)throws Exception{
  ArrayList<Row> found=new ArrayList<>();for(Row x:prior){if(x.label.equals("p"+x.id))continue;String pattern=Pattern.quote(x.label)+"(?:a|u|ie|em|y|ach)?";if(x.label.endsWith("a"))pattern+="|"+Pattern.quote(x.label.substring(0,x.label.length()-1))+"(?:y|ie|e|a|ach|om)";if(cue(r.text,"\\b(?:"+pattern+")\\b"))found.add(x);}
  if(found.size()==1)return found.get(0).label;
  if(found.isEmpty()&&!prior.isEmpty()&&cue(r.text,"\\b(?:niej|nim|nich|niego|tej podstawie|tym elemencie|powyzej|na ostatniej|na ostatnim)\\b"))return prior.get(prior.size()-1).label;
  throw new IOException(BAD);
 }
 static Plan compile(String text)throws Exception{
  String t=fold(text);String[] lines=clauses(text);need(t.length()<=1200&&HEAD.matcher(lines[0]).find()&&GOAL.matcher(lines[0]).find()&&!UNSUPPORTED.matcher(t).find()&&lines.length>=3&&lines.length<=7&&!N.matcher(lines[0].replace("3d","")).find());Plan p=new Plan();p.text=text;p.sourceSha=ArtifactPhoto.sha(text.getBytes(StandardCharsets.UTF_8));Set<String> labels=new HashSet<>();
  for(int i=1;i<lines.length;i++){
   Row r=new Row();r.id=i;r.text=lines[i].replaceAll("(?<=\\d)x(?=\\d)"," x ");TreeMap<Integer,Double> values=new TreeMap<>();Matcher m=N.matcher(r.text);while(m.find())values.put(m.start(),num(m.group(1)));
   for(int k=0;k<COUNT_WORDS.length;k++){m=Pattern.compile("\\b"+COUNT_WORDS[k]+"\\b").matcher(r.text);while(m.find())values.put(m.start(),(double)COUNTS[k]);}
   r.numbers.addAll(values.values());need(r.numbers.size()>=1&&r.numbers.size()<=8);
   r.shape=unique(SHAPE,SHAPE_PAT,r.text,false);r.color=unique(COLOR,COLOR_PAT,r.text,false);r.surface=unique(MAT,MAT_PAT,r.text,true);if(r.surface==null)r.surface="solid";
   m=Pattern.compile("\\b(?:o nazwie|nazwij|nazwa) ([a-z0-9_]{1,20})\\b").matcher(r.text);r.label=m.find()?m.group(1):"p"+i;need(labels.add(r.label));p.csg|=CSG.matcher(r.text).find();p.rows.add(r);
  }
  for(Row r:p.rows){
   int i=r.id;List<Row> prior=p.rows.subList(0,i-1);double[] d=dims(r);if(!p.csg&&cue(r.text,"\\bsrednic\\w*\\b")&&Arrays.asList("walec","stozek","kula").contains(r.shape)){r.slot(d[0]);if(!"kula".equals(r.shape))r.slot(d[2]);}else for(double v:d)r.slot(v);
   if(p.csg){
    need(r.color==null&&r.surface.equals("solid"));boolean cut=CUT.matcher(r.text).find();long[] pos=new long[3],sz=new long[3];for(int k=0;k<3;k++)sz[k]=Math.round(d[k]*100);
    if(i==1)need(!cut);else{Matcher m=Pattern.compile("(?:od|punktu|naroznik)\\s+(?:punktu )?(-?\\d+(?:[.,]\\d+)?)\\s*/\\s*(-?\\d+(?:[.,]\\d+)?)\\s*/\\s*(-?\\d+(?:[.,]\\d+)?)\\s*cm").matcher(r.text);need(m.find());for(int k=0;k<3;k++){double v=num(m.group(k+1));r.slot(v);pos[k]=Math.round(v*100);}}
    p.solid.add(new SolidBoolean067.Op(!cut,pos,sz));p.canonical.add((cut?"cut":"add")+"|"+pos[0]+","+pos[1]+","+pos[2]+"|"+sz[0]+","+sz[1]+","+sz[2]);
   }else{
    need(r.shape!=null&&r.color!=null);String kind=relation(r.text);int c=count(r);String[] args;
    switch(kind){
     case "ground":need(i==1&&c==1);args=new String[0];break;
     case "raised":need(i==1&&c==1);double raised=field(r,"(\\d+(?:[.,]\\d+)?) cm (?:nad podlog|nad ziem|od ziem|od podlog)");r.slot(raised);args=new String[]{fmt(raised)};break;
     case "top":case "bridge":need(c==1);args=new String[]{reference(r,prior)};break;
     case "legs":case "pair":need(c==(kind.equals("legs")?4:2));double inset=field(r,"(\\d+(?:[.,]\\d+)?) cm od krawedz");r.slot(inset);r.slot(c);String target=reference(r,prior);args=kind.equals("legs")?new String[]{target,fmt(inset)}:new String[]{target,axis(r),fmt(inset)};break;
     case "row":case "ring":need(c>=2&&c<=8);r.slot(c);target=reference(r,prior);double dist=field(r,kind.equals("row")?"(?:co|odstep(?: srodkow)?|odleglosc(?: srodkow)?)\\s*(\\d+(?:[.,]\\d+)?) cm":"promien\\w*\\s*(\\d+(?:[.,]\\d+)?) cm");r.slot(dist);args=kind.equals("row")?new String[]{fmt(c),target,axis(r),fmt(dist)}:new String[]{fmt(c),target,fmt(dist)};break;
     default:throw new IOException(BAD);
    }
    NaturalComposition066.Row row=new NaturalComposition066.Row();row.name=r.label;row.shape=RelationalModel065.shape(r.shape);row.color=RelationalModel065.color(r.color);row.surface=r.surface;row.W=d[0];row.D=d[1];row.H=d[2];row.kind=kind;row.args=args;p.assembly.add(row);
    p.canonical.add(String.join("|",r.color,r.shape,r.label,fmt(d[0]),fmt(d[1]),fmt(d[2]),kind,String.join(",",args),r.surface));
   }
   r.complete();
  }
  return p;
 }
 static JSONObject step(String id,String tool,String effect,JSONObject args)throws Exception{return new JSONObject().put("id",id).put("tool",tool).put("effect",effect).put("args",args);}
 static JSONArray typedRows(Plan p)throws Exception{
  JSONArray rows=new JSONArray();if(p.csg){for(SolidBoolean067.Op op:p.solid){JSONArray pos=new JSONArray(),sz=new JSONArray();for(int k=0;k<3;k++){pos.put(op.p[k]);sz.put(op.s[k]);}rows.put(new JSONArray().put(op.add?"add":"cut").put(pos).put(sz));}}
  else for(int i=0;i<p.assembly.size();i++){NaturalComposition066.Row r=p.assembly.get(i);Row fact=p.rows.get(i);JSONArray args=new JSONArray();for(String v:r.args)args.put(v);rows.put(new JSONArray().put(fact.color).put(fact.shape).put(r.name).put(fmt(r.W)).put(fmt(r.D)).put(fmt(r.H)).put(r.kind).put(args).put(r.surface));}
  return rows;
 }
 static JSONObject envelope(Plan p)throws Exception{
  JSONArray steps=new JSONArray().put(step("derive","unique_source_geometry_plan","local_read",new JSONObject().put("source_sha",p.sourceSha).put("clause_count",p.rows.size())))
   .put(step("build",p.csg?"local_rectilinear_csg":"local_assembly","local_candidate",new JSONObject().put("rows",typedRows(p))))
   .put(step("verify","inspect_local_glb","local_read",new JSONObject().put("source_goal",p.sourceSha)));
  return GoalContract068.build(p.sourceSha,ArtifactPhoto.sha("no-project-local-candidate".getBytes(StandardCharsets.UTF_8)),steps,"none",3);
 }
 static Map<String,byte[]> archive(byte[] blob,boolean csg)throws Exception{
  need(blob!=null&&blob.length<=ArtifactPhoto.MAX_ZIP);Map<String,byte[]> m=new HashMap<>();
  Set<String> names=new HashSet<>(Arrays.asList("model.glb","preview.png","report.json"));if(!csg)names.add("recipe.json");
  try(ZipInputStream z=new ZipInputStream(new ByteArrayInputStream(blob))){ZipEntry e;while((e=z.getNextEntry())!=null){String n=e.getName();need(names.contains(n)&&!m.containsKey(n)&&!e.isDirectory());byte[] raw=ArtifactPhoto.readBounded(z,n.equals("model.glb")?SceneRender066.CAP:n.equals("preview.png")?6*1024*1024:65536);need(raw.length>0);m.put(n,raw);z.closeEntry();}}
  need(m.keySet().equals(names));return m;
 }
 static JSONObject verify(File cache,byte[] blob,boolean csg)throws Exception{
  Map<String,byte[]> entries=archive(blob,csg);byte[] raw=entries.get("model.glb"),png=entries.get("preview.png");PngAlpha056.decode(png);
  JSONObject report=new JSONObject(new String(entries.get("report.json"),StandardCharsets.UTF_8));List<double[][]> tris=SceneRender066.scene(cache,raw);need(tris.size()==report.getInt("triangles"));
  double[] low={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},high={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};for(double[][] t:tris)for(double[] v:t)for(int k=0;k<3;k++){low[k]=Math.min(low[k],v[k]);high[k]=Math.max(high[k],v[k]);}
  JSONObject e=new JSONObject().put("artifact_sha256",ArtifactPhoto.sha(blob)).put("glb_sha256",ArtifactPhoto.sha(raw)).put("triangles",tris.size()).put("asset_dims_m",new JSONArray().put(high[0]-low[0]).put(high[1]-low[1]).put(high[2]-low[2])).put("local",true).put("network","none").put("preview","geometry-only").put("model_invoked",false);
  if(csg){
   Map<String,Integer> edges=new HashMap<>();double volume=0;for(double[][] t:tris){
    double[] a=t[0],b=t[1],c=t[2],v=GlbLathe063.cross(b,c);volume+=(a[0]*v[0]+a[1]*v[1]+a[2]*v[2])/6;
    for(int k=0;k<3;k++){String x=GlbWallOpen065.key(t[k]),y=GlbWallOpen065.key(t[(k+1)%3]),key=x.compareTo(y)<0?x+"|"+y:y+"|"+x;edges.put(key,edges.getOrDefault(key,0)+1);}
   }for(int n:edges.values())need(n==2);need(Math.abs(volume-report.getDouble("volume_m3"))<1e-7);
   e.put("volume_m3",volume).put("watertight_edges",true);return e;
  }
  JSONObject recipe=CreativeProtocol.validate(new JSONObject(new String(entries.get("recipe.json"),StandardCharsets.UTF_8)));JSONArray parts=recipe.getJSONArray("parts"),mats=recipe.getJSONArray("materials");Map<String,JSONObject> bypart=new HashMap<>(),bymat=new HashMap<>();for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);bypart.put(p.getString("name"),p);}for(int i=0;i<mats.length();i++){JSONObject m=mats.getJSONObject(i);bymat.put(m.getString("id"),m);}
  ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);int n=h.getInt(12);JSONObject doc=new JSONObject(new String(raw,20,n,StandardCharsets.UTF_8));byte[] bin=Arrays.copyOfRange(raw,28+n,raw.length);ByteBuffer data=ByteBuffer.wrap(bin).order(ByteOrder.LITTLE_ENDIAN);JSONArray nodes=doc.getJSONArray("nodes");need(nodes.length()==parts.length());
  for(int i=0;i<nodes.length();i++){
   JSONObject node=nodes.getJSONObject(i),p=bypart.remove(node.getString("name"));need(p!=null);JSONObject prim=doc.getJSONArray("meshes").getJSONObject(node.getInt("mesh")).getJSONArray("primitives").getJSONObject(0),a=doc.getJSONArray("accessors").getJSONObject(prim.getJSONObject("attributes").getInt("POSITION")),v=doc.getJSONArray("bufferViews").getJSONObject(a.getInt("bufferView"));
   double[] lo={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},hi={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};int start=v.optInt("byteOffset",0)+a.optInt("byteOffset",0),stride=v.getInt("byteStride"),count=a.getInt("count");need(stride>=12&&count>=3&&start>=0&&(long)start+(long)(count-1)*stride+12<=bin.length);
   for(int j=0;j<count;j++)for(int k=0;k<3;k++){double x=data.getFloat(start+j*stride+k*4);lo[k]=Math.min(lo[k],x);hi[k]=Math.max(hi[k],x);}
   JSONArray pos=p.getJSONArray("position"),size=p.getJSONArray("size");double[] center={pos.getDouble(0),pos.getDouble(2),-pos.getDouble(1)},dims={size.getDouble(0),size.getDouble(2),size.getDouble(1)};
   for(int k=0;k<3;k++)need(Math.abs((hi[k]+lo[k])/2-center[k])<1e-5&&Math.abs(hi[k]-lo[k]-dims[k])<1e-5);
   JSONObject m=bymat.get(p.getString("material")),pbr=doc.getJSONArray("materials").getJSONObject(prim.getInt("material")).getJSONObject("pbrMetallicRoughness");need(Math.abs(pbr.getDouble("metallicFactor")-m.getDouble("metallic"))<1e-7&&Math.abs(pbr.getDouble("roughnessFactor")-m.getDouble("roughness"))<1e-7);
   boolean solid=m.getString("texture").equals("solid");JSONArray color=pbr.getJSONArray("baseColorFactor");need(color.length()==4);for(int k=0;k<4;k++)need(Math.abs(color.getDouble(k)-(solid&&k<3?m.getJSONArray("color").getDouble(k):1))<1e-7);
   if(!solid){JSONObject im=doc.getJSONArray("images").getJSONObject(doc.getJSONArray("textures").getJSONObject(pbr.getJSONObject("baseColorTexture").getInt("index")).getInt("source"));JSONObject view=doc.getJSONArray("bufferViews").getJSONObject(im.getInt("bufferView"));int off=view.getInt("byteOffset"),length=view.getInt("byteLength");need(off>=0&&length>0&&(long)off+length<=bin.length&&Arrays.equals(Arrays.copyOfRange(bin,off,off+length),SketchGlb060.texture(m)));}
  }
  need(bypart.isEmpty());return e.put("parts",parts.length()).put("materials",mats.length());
 }
 static AbsoluteModel064.Result execute(File cache,Plan p)throws Exception{
  need(p!=null&&!p.bad);JSONObject goal=envelope(p);need(GoalContract068.validPlan(goal));JSONArray steps=goal.getJSONArray("steps"),proof=new JSONArray();
  need(p.sourceSha.equals(ArtifactPhoto.sha(p.text.getBytes(StandardCharsets.UTF_8)))&&goal.getJSONObject("constraints").getString("network").equals("none")&&GoalContract068.canonical(steps.getJSONObject(1).getJSONObject("args").getJSONArray("rows")).equals(GoalContract068.canonical(typedRows(p))));
  proof.put(GoalContract068.stepResult(steps.getJSONObject(0),"verified",new JSONObject().put("source_sha",p.sourceSha).put("clause_count",p.rows.size()).put("method","unique_source_facts").put("model_invoked",false),"Local typed geometry plan derived and checked"));
  AbsoluteModel064.Result out;
  if(p.csg){GlbFit062.Result r=SolidBoolean067.build(cache,p.solid);out=new AbsoluteModel064.Result();out.archive=r.archive;out.png=r.png;out.anchor=new JSONObject().put("kind","local_chat_history");}
  else out=NaturalComposition066.build(cache,p.assembly);
  proof.put(GoalContract068.stepResult(steps.getJSONObject(1),"verified",new JSONObject().put("artifact_sha256",ArtifactPhoto.sha(out.archive)),"Local candidate built"));
  JSONObject e=verify(cache,out.archive,p.csg);proof.put(GoalContract068.stepResult(steps.getJSONObject(2),"verified",e,"Actual local GLB geometry and materials verified"));
  out.anchor.put("scene_goal068",new JSONObject().put("plan_sha",goal.getString("plan_sha")).put("artifact_sha256",e.getString("artifact_sha256")).put("model_invoked",false));
  out.answer="Utworzyłem zweryfikowany lokalny model 3D z celu: "+e.getInt("triangles")+" trójkątów. Wykonałem plan, budowę i sprawdzenie rzeczywistej geometrii oraz materiałów. Bez użycia modelu AI, GitHuba i folderu projektu. Podgląd geometryczny, nie fotorealistyczny render. ZIP zawiera rzeczywisty GLB.";
  return out;
 }
}
