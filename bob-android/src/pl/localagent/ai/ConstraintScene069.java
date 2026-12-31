package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Concise, grounded geometry constraints; no object-category templates. */
final class ConstraintScene069 {
 static final String BAD="Nie utworzyłem modelu z więzów wymiarowych. Podaj wspólny materiał, podstawę i położenie, a brakujący wymiar tylko jako jednoznaczne powiązanie (np. nogi do podłogi, płyty na całej głębokości podstawy). Nie zgaduję niewskazanych wymiarów, nie pomijam nierozpoznanych szczegółów.";
 static final Pattern HEAD=Pattern.compile("(?:chce|chcialbym|chcialabym|potrzebuje|zrob|stworz|zbuduj|wymodeluj|przygotuj) (?:mi )?(?:(drewniany|metalowy|kamienny|tkaninowy) )?(?:prosty )?model 3d(?: ([a-z][a-z0-9_]{0,19}))?(?: z (drewna|metalu|kamienia|tkaniny))?\\s*:");
 static final Pattern ROOT=Pattern.compile("([a-z][a-z0-9_]{0,19})(?: to (blat|podstawa|polka|platforma|plyta|deska|belka|podest|prostopadloscian|bryla|walec|kula|kule|stozek|stozka|walca))?\\s+(?:o wymiarach )?([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*(?:x|×|na)\\s*([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*(?:(?:x|×|na)\\s*([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*cm|cm,?\\s*grubosc ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm),?\\s*(na ziemi|na podlodze|(?:gora|wierzch|spod) ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm (?:nad ziemia|nad podloga|od podlogi))");
 static final Pattern LEGS=Pattern.compile("(?:cztery|4) (?:nogi|wsporniki|slupki)(?: o nazwie ([a-z][a-z0-9_]{0,19}))?\\s+([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*(?:x|×|na)\\s*([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm\\s+(?:pod naroznikami|w naroznikach|pod czterema naroznikami) ([a-z][a-z0-9_]{0,19})\\s+(?:do podlogi|do ziemi|od podlogi)(?:,?\\s*(?:odsun|odstep) ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm(?: od krawedzi)?)?");
 static final Pattern PAIR=Pattern.compile("(?:dwie|2) (?:plyty|scianki|deski)(?: o nazwie ([a-z][a-z0-9_]{0,19}))?\\s+([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm grubosci(?:,? i|,) ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm wysokosci\\s+na calej (glebokosci|szerokosci) ([a-z][a-z0-9_]{0,19})\\s+(po lewej i prawej stronie|z przodu i z tylu)(?:,?\\s*(?:odsun|odstep) ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm(?: od krawedzi)?)?");
 static final Pattern BRIDGE=Pattern.compile("([a-z][a-z0-9_]{0,19}) na obu ([a-z][a-z0-9_]{0,19}),?\\s+(?:taka sama|tej samej) szerokosc(?:i)? i glebokosc(?:i)? (?:jak|co) ([a-z][a-z0-9_]{0,19}),?\\s+grubosc ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm");
 static final Pattern TOP=Pattern.compile("na (?:srodku )?([a-z][a-z0-9_]{0,19}) (?:postaw|dodaj|poloz|umiesc|ustaw) (?:(\\w+) )?(?:(\\w+) )?(blat|podstawa|polka|platforma|plyta|deska|belka|podest|prostopadloscian|bryla|walec|kula|kule|stozek|stozka|walca)\\b(?: o nazwie ([a-z][a-z0-9_]{0,19}))?\\s*,?\\s*(.+)");
 static final Pattern TRIPLE=Pattern.compile("(?:o wymiarach )?([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*(?:x|×|na)\\s*([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*(?:x|×|na)\\s*([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm");
 static final Pattern CIRC=Pattern.compile("(?:o )?srednic[ay] ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm(?:,? i|,) (?:o )?wysokosci ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm");
 static final Pattern SPHERE=Pattern.compile("(?:o )?srednic[ay] ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm");
 static final Map<String,String> COLORS=NaturalComposition066.map("bial","biala","czarn","czarna","szar","szara","czerwon","czerwona","niebiesk","niebieska","zielon","zielona","brazow","brazowa","zolt","zolta");
 static final Map<String,String> ADJ=NaturalComposition066.map("drewnian","wood","metalow","metal","kamienn","stone","tkaninow","fabric");
 static final Map<String,String> SHAPES=NaturalComposition066.map("blat","bryla","podstawa","bryla","polka","bryla","platforma","bryla","plyta","bryla","deska","bryla","belka","bryla","podest","bryla","prostopadloscian","bryla","bryla","bryla","walec","walec","kula","kula","kule","kula","stozek","stozek","stozka","stozek","walca","walec");
 static final Map<String,String> ALIASES=NaturalComposition066.map("blatu","blat","blacie","blat","blatem","blat","podstawy","podstawa","podstawie","podstawa","podstawa","podstawa","polce","polka","polki","polka","platformie","platforma","platformy","platforma","bokach","boki","bokow","boki","plytach","plyta","podestu","podest","podescie","podest","desce","deska","belce","belka","wspornikach","wspornik","slupkach","slupek");
 static final Map<String,String> MATS=NaturalComposition066.map("drewniany","wood","metalowy","metal","kamienny","stone","tkaninowy","fabric","drewna","wood","metalu","metal","kamienia","stone","tkaniny","fabric");
 static class Plan{boolean bad;String text,surface,color;List<NaturalComposition066.Row> rows=new ArrayList<>();List<String> clauses=new ArrayList<>();List<String> canonical=new ArrayList<>();}
 static String fold(String t){return NaturalChat.fold(t).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double num(String s){return Double.parseDouble(s.replace(',','.'));}
 static String fmt(double v){return java.math.BigDecimal.valueOf(Math.round(v*10000)/10000.).stripTrailingZeros().toPlainString();}
 static String defaultColor(String surface){return surface.equals("wood")?"brazowa":"szara";}
 static class Ref{NaturalComposition066.Row row;double z;}
 static String ref(String word,Map<String,Ref> known)throws Exception{if(known.containsKey(word))return word;String v=ALIASES.get(word);need(v!=null&&known.containsKey(v));return v;}
 static String[] appearance(String[] words,String defSurface,String defColor)throws Exception{
  String surface=defSurface,color=defColor;boolean sc=false,sm=false;
  for(String w:words){if(w==null)continue;String col=null,mat=null;for(String k:COLORS.keySet())if(w.matches(k+"(?:a|e|y|i|ego|ej|ym|ych|u)?"))col=COLORS.get(k);for(String k:ADJ.keySet())if(w.matches(k+"(?:a|e|y|i|ego|ej|ym|ych|u)?"))mat=ADJ.get(k);
   if(col!=null&&!sc){color=col;sc=true;}else if(mat!=null&&!sm){surface=mat;sm=true;}else throw new IOException(BAD);
  }if(sm&&!sc)color=defaultColor(surface);return new String[]{surface,color};
 }
 static Ref add(Plan p,Map<String,Ref> known,String name,String shape,double w,double d,double h,String kind,String[] args,String surface,String color,String clause)throws Exception{
  need(!known.containsKey(name)&&name.length()<=20&&w>=1.5&&w<=400&&d>=1.5&&d<=400&&h>=1.5&&h<=400);
  NaturalComposition066.Row r=new NaturalComposition066.Row();r.name=name;r.shape=RelationalModel065.shape(shape);r.color=RelationalModel065.color(color);r.W=w;r.D=d;r.H=h;r.kind=kind;r.args=args;r.surface=surface;p.rows.add(r);p.clauses.add(clause);
  p.canonical.add(String.join("|",name,shape,fmt(w),fmt(d),fmt(h),kind,String.join(",",args),surface,color));Ref x=new Ref();x.row=r;known.put(name,x);return x;
 }
 static Plan compile(String text,Matcher head,String t)throws Exception{
  need(!SceneHostCompiler068.UNSUPPORTED.matcher(t).find());String m1=head.group(1),m2=head.group(3);need((m1!=null)!=(m2!=null));Plan p=new Plan();p.text=text;p.surface=MATS.get(m1!=null?m1:m2);p.color=defaultColor(p.surface);
  String[] raw=t.substring(head.end()).split(";|\\.(?=\\s|$)|,\\s*(?:a\\s+)?(?=(?:cztery|4|dwie|2)\\s+(?:nogi|wsporniki|slupki|plyty|scianki|deski)\\b|na\\s+(?:srodku\\s+)?[a-z0-9_]+\\s+(?:postaw|dodaj|poloz|umiesc|ustaw)\\b)");
  List<String> clauses=new ArrayList<>();for(String v:raw){v=v.replaceAll("^[ ,.!?]+|[ ,.!?]+$","");if(!v.isEmpty())clauses.add(v);}need(clauses.size()>=2&&clauses.size()<=8);Map<String,Ref> known=new LinkedHashMap<>();String root=null;
  for(int i=0;i<clauses.size();i++){String s=clauses.get(i);Matcher m;
   if(i==0){m=ROOT.matcher(s);need(m.matches());String name=m.group(1),shape=SHAPES.get(m.group(2)==null?name:m.group(2));need("bryla".equals(shape));double w=num(m.group(3)),d=num(m.group(4)),h=num(m.group(5)!=null?m.group(5):m.group(6)),z=m.group(8)==null?0:num(m.group(8))-(m.group(7).startsWith("gora")||m.group(7).startsWith("wierzch")?h:0);need(z>=0&&z<=400);
    Ref r=add(p,known,name,shape,w,d,h,z==0?"ground":"raised",z==0?new String[0]:new String[]{fmt(z)},p.surface,p.color,s);r.z=z;root=name;continue;}
   m=LEGS.matcher(s);if(m.matches()){String name=m.group(1)==null?"noga":m.group(1),parent=ref(m.group(4),known);Ref r=known.get(parent);need(parent.equals(root)&&r.z>0);add(p,known,name,"bryla",num(m.group(2)),num(m.group(3)),r.z,"legs",new String[]{parent,fmt(m.group(5)==null?0:num(m.group(5)))},p.surface,p.color,s);continue;}
   m=PAIR.matcher(s);if(m.matches()){String name=m.group(1)==null?"boki":m.group(1),parent=ref(m.group(5),known);NaturalComposition066.Row r=known.get(parent).row;double th=num(m.group(2)),h=num(m.group(3));String axis=m.group(6).startsWith("po lewej")?"x":"y";need(m.group(4).equals("glebokosci")==axis.equals("x"));
    add(p,known,name,"bryla",axis.equals("x")?th:r.W,axis.equals("x")?r.D:th,h,"pair",new String[]{parent,axis,fmt(m.group(7)==null?0:num(m.group(7)))},p.surface,p.color,s);continue;}
   m=BRIDGE.matcher(s);if(m.matches()){String name=m.group(1),parent=ref(m.group(2),known),base=ref(m.group(3),known);NaturalComposition066.Row r=known.get(parent).row,b=known.get(base).row;need(r.kind.equals("pair")&&r.args[0].equals(base));add(p,known,name,"bryla",b.W,b.D,num(m.group(4)),"bridge",new String[]{parent},p.surface,p.color,s);continue;}
   m=TOP.matcher(s);need(m.matches());String parent=ref(m.group(1),known),shape=SHAPES.get(m.group(4)),name=m.group(5)==null?m.group(4):m.group(5);String[] mat=appearance(new String[]{m.group(2),m.group(3)},p.surface,p.color);String tail=m.group(6);Matcher q=TRIPLE.matcher(tail);double w,d,h;
   if(q.matches()){w=num(q.group(1));d=num(q.group(2));h=num(q.group(3));}
   else if((shape.equals("walec")||shape.equals("stozek"))&&(q=CIRC.matcher(tail)).matches()){w=d=num(q.group(1));h=num(q.group(2));}
   else if(shape.equals("kula")&&(q=SPHERE.matcher(tail)).matches()){w=d=h=num(q.group(1));}
   else throw new IOException(BAD);
   add(p,known,name,shape,w,d,h,"top",new String[]{parent},mat[0],mat[1],s);
  }return p;
 }
 static Plan request(String text){
  if(text==null||text.length()>1200)return null;String t=fold(text);Matcher m=HEAD.matcher(t);if(!m.lookingAt()||m.group(1)==null&&m.group(3)==null)return null;
  if(AbsoluteModel064.request(text)!=null||RelationalModel065.request(text)!=null||CompositionModel066.request(text)!=null)return null;List<NaturalComposition066.Row> old=NaturalComposition066.request(text);List<SolidBoolean067.Op> csg=SolidBoolean067.request(text);if(old!=null&&!old.isEmpty()||csg!=null&&!csg.isEmpty())return null;SceneHostCompiler068.Plan legacy=SceneHostCompiler068.request(text);if(legacy!=null&&!legacy.bad)return null;
  try{return compile(text,m,t);}catch(Exception e){Plan p=new Plan();p.bad=true;return p;}
 }
 static double linear(String hex){double v=Integer.parseInt(hex,16)/255.;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);}
 static double[] checkPart(Map<String,JSONObject> actual,Map<String,JSONObject> mats,NaturalComposition066.Row r,String name,double x,double y,double z)throws Exception{
  JSONObject p=actual.remove(name);need(p!=null);JSONObject m=mats.get(p.getString("material"));need(m!=null);double[] pos={x/100,y/100,(z+r.H/2)/100},size={r.W/100,r.D/100,r.H/100};JSONArray a=p.getJSONArray("position"),b=p.getJSONArray("size"),color=m.getJSONArray("color");
  for(int i=0;i<3;i++){need(Math.abs(a.getDouble(i)-pos[i])<1e-6&&Math.abs(b.getDouble(i)-size[i])<1e-6&&Math.abs(color.getDouble(i)-linear(r.color.substring(i*2,i*2+2)))<1e-7);}need(m.getString("texture").equals(r.surface));return new double[]{x,y,z,r.W,r.D,r.H};
 }
 static void checkConstraints(List<NaturalComposition066.Row> rows,JSONObject recipe)throws Exception{
  Map<String,JSONObject> actual=new HashMap<>(),mats=new HashMap<>();JSONArray ps=recipe.getJSONArray("parts"),ms=recipe.getJSONArray("materials");for(int i=0;i<ps.length();i++){JSONObject p=ps.getJSONObject(i);actual.put(p.getString("name"),p);}for(int i=0;i<ms.length();i++){JSONObject m=ms.getJSONObject(i);mats.put(m.getString("id"),m);}
  Map<String,List<double[]>> groups=new HashMap<>();
  for(NaturalComposition066.Row r:rows){List<double[]> g=new ArrayList<>();if(r.kind.equals("ground")||r.kind.equals("raised"))g.add(checkPart(actual,mats,r,r.name,0,0,r.args.length==0?0:num(r.args[0])));
   else{List<double[]> parent=groups.get(r.args[0]);need(parent!=null&&!parent.isEmpty());double[] a=parent.get(0);double x=a[0],y=a[1],z=a[2],top=z+a[5],pw=a[3],pd=a[4];
    switch(r.kind){
     case "top":g.add(checkPart(actual,mats,r,r.name,x,y,top));break;
     case "legs":need(Math.abs(r.H-z)<1e-8);double inset=num(r.args[1]),ox=(pw-r.W)/2-inset,oy=(pd-r.D)/2-inset;int j=0;for(int sy:new int[]{-1,1})for(int sx:new int[]{-1,1})g.add(checkPart(actual,mats,r,r.name+"_"+(++j),x+sx*ox,y+sy*oy,0));break;
     case "pair":boolean xx=r.args[1].equals("x");double offset=(xx?(pw-r.W)/2:(pd-r.D)/2)-num(r.args[2]);for(int k=0;k<2;k++){int sign=k==0?-1:1;g.add(checkPart(actual,mats,r,r.name+"_"+(k+1),x+(xx?sign*offset:0),y+(xx?0:sign*offset),top));}break;
     case "bridge":need(parent.size()==2);double[] b=parent.get(1);need(Math.abs(top-b[2]-b[5])<1e-8);g.add(checkPart(actual,mats,r,r.name,(x+b[0])/2,(y+b[1])/2,top));break;
     default:throw new IOException(BAD);
    }
   }groups.put(r.name,g);
  }need(actual.isEmpty());
 }
 static AbsoluteModel064.Result execute(File cache,Plan p)throws Exception{
  need(p!=null&&!p.bad);Plan q=request(p.text);need(q!=null&&!q.bad&&q.canonical.equals(p.canonical)&&q.clauses.equals(p.clauses));String source=ArtifactPhoto.sha(p.text.getBytes(StandardCharsets.UTF_8));
  JSONArray facts=new JSONArray(),rows=new JSONArray();for(int i=0;i<p.rows.size();i++){facts.put(p.clauses.get(i));rows.put(p.canonical.get(i));}
  JSONArray steps=new JSONArray().put(new JSONObject().put("id","derive").put("tool","local_constraint_geometry").put("args",new JSONObject().put("facts",facts)).put("effect","local_read")).put(new JSONObject().put("id","build").put("tool","local_assembly").put("args",new JSONObject().put("rows",rows)).put("effect","local_candidate")).put(new JSONObject().put("id","verify").put("tool","inspect_local_glb").put("args",new JSONObject().put("source_goal",source)).put("effect","local_read"));
  JSONObject plan=GoalContract068.build(source,ArtifactPhoto.sha("no-project-local-candidate".getBytes(StandardCharsets.UTF_8)),steps,"none",3);need(GoalContract068.validPlan(plan));
  AbsoluteModel064.Result out=NaturalComposition066.build(cache,q.rows);Map<String,byte[]> entries=SceneHostCompiler068.archive(out.archive,false);JSONObject recipe=new JSONObject(new String(entries.get("recipe.json"),StandardCharsets.UTF_8));checkConstraints(q.rows,recipe);
  JSONObject proof=SceneHostCompiler068.verify(cache,out.archive,false);JSONArray verified=new JSONArray();verified.put(GoalContract068.stepResult(steps.getJSONObject(0),"verified",new JSONObject().put("source_sha",source).put("groups",q.rows.size()),"Source constraints checked").getString("id"));verified.put(GoalContract068.stepResult(steps.getJSONObject(1),"verified",new JSONObject().put("artifact_sha256",proof.getString("artifact_sha256")),"Local candidate built").getString("id"));verified.put(GoalContract068.stepResult(steps.getJSONObject(2),"verified",proof,"Actual geometry and materials verified").getString("id"));out.anchor.put("constraint_scene069",new JSONObject().put("source_sha",source).put("plan_sha",plan.getString("plan_sha")).put("artifact_sha256",proof.getString("artifact_sha256")).put("model_invoked",false).put("verified_steps",verified));
  out.answer="Utworzyłem lokalny model 3D z więzów wymiarowych: "+proof.getInt("parts")+" części, "+proof.getInt("triangles")+" trójkątów. Wspólny materiał i naturalny domyślny kolor, wymiary wyliczone z relacji (podparcie do podłogi, pełna szerokość/głębokość, narożniki bez odsunięcia), jeżeli je wskazałeś. Sprawdziłem rzeczywistą geometrię i materiały; podgląd uproszczony, nie fotorealizm ani ocena nośności. ZIP zawiera GLB i edytowalną receptę. Bez AI i internetu.";return out;
 }
}
