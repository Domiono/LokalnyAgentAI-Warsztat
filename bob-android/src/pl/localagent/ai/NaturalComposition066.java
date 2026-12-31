package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;

final class NaturalComposition066 {
 static final String N=CompositionModel066.N,ID=CompositionModel066.ID;
 static final String HELP="Opisz każdą część osobnym zdaniem, np. „Zrób model 3D stojaka. Podstawa to szara płyta o szerokości 60 cm, głębokości 40 cm i grubości 5 cm, na ziemi. Na podstawie postaw czerwony walec o nazwie slupek, o średnicy 12 cm i wysokości 35 cm.” Możesz podać także cztery nogi pod narożnikami, rząd, okrąg lub dwie płyty po bokach z płytą ułożoną na obu. Nie zgaduję pominiętych wymiarów ani szczegółów.";
 static final String BAD="Nie utworzyłem modelu z opisu. Sprawdź niepowtarzalne nazwy, kompletne wymiary, dopasowanie na podstawie i brak przenikania. Nie pomijam nierozpoznanych szczegółów. "+HELP;
 static Map<String,String> map(String... v){Map<String,String> r=new LinkedHashMap<>();for(int i=0;i<v.length;i+=2)r.put(v[i],v[i+1]);return r;}
 static final Map<String,String> COLORS=map("bial","biala","czarn","czarna","szar","szara","czerwon","czerwona","niebiesk","niebieska","zielon","zielona","brazow","brazowa","zolt","zolta"),
 MATERIAL=map("drewnian","wood","metalow","metal","kamienn","stone","tkaninow","fabric"),
 SHAPES=map("plyta","bryla","plyte","bryla","plyty","bryla","deska","bryla","deske","bryla","deski","bryla","bryla","bryla","bryle","bryla","bryly","bryla","prostopadloscian","bryla","prostopadlosciany","bryla","noga","bryla","nogi","bryla","noge","bryla","walec","walec","walce","walec","kula","kula","kule","kula","kuli","kula","stozek","stozek","stozki","stozek"),
 COUNTS=map("dwa","2","dwie","2","trzy","3","cztery","4","piec","5","szesc","6","siedem","7","osiem","8","2","2","3","3","4","4","5","5","6","6","7","7","8","8"),
 ALIASES=map("podstawie","podstawa","podstawy","podstawa","podstawa","podstawa","blacie","blat","blatem","blat","blatu","blat","polce","polka","polka","polka","polki","polka","platformie","platforma","platforma","platforma","platformy","platforma","bokach","boki","wspornikach","wsporniki","slupkach","slupki");
 static final String ADJ="(?:a|e|y|i|a?ego|ej|ym|ych|u)?";
 static final Pattern HEAD=Pattern.compile("(?:zrob|stworz|zbuduj|wymodeluj|przygotuj) (?:mi )?(?:prosty |wlasny )?model 3d(?: [a-z0-9_-]+){1,6}"),
 ROOT=Pattern.compile("(?:niech )?("+ID+") (?:to|ma byc|bedzie) (.+)"),
 PLACED=Pattern.compile("(na obu|na|pod) (?:srodku )?("+ID+") (?:postaw|poloz|umiesc|ustaw|dodaj|daj) (.+)"),
 DESC=Pattern.compile("(?:(\\w+) )?("+String.join("|",COLORS.keySet())+")"+ADJ+" (?:(?:("+String.join("|",MATERIAL.keySet())+")"+ADJ+") )?("+String.join("|",SHAPES.keySet())+")\\b(?: o nazwie ("+ID+"))?\\s*,?\\s*(.+)"),
 GROUND=Pattern.compile(",?\\s*(?:na ziemi|na podlodze|stoi na ziemi|lezy na ziemi)"),
 RAISED=Pattern.compile(",?\\s*(?:ze spodem|spod) ("+N+") cm (?:nad ziemia|nad podloga|od ziemi|od podlogi)"),
 LEGS=Pattern.compile(",?\\s*po jednej w kazdym narozniku,? ("+N+") cm od krawedzi"),
 ROW=Pattern.compile(",?\\s*w rzedzie wzdluz (szerokosci|glebokosci) co ("+N+") cm"),
 RING=Pattern.compile(",?\\s*w okregu o promieniu ("+N+") cm"),
 PAIR=Pattern.compile(",?\\s*(po lewej i prawej stronie|z przodu i z tylu),? ("+N+") cm od krawedzi");
 static final Pattern[] DIMS={
  Pattern.compile("(?:o wymiarach )?("+N+")\\s*(?:na|x|×)\\s*("+N+")\\s*(?:na|x|×)\\s*("+N+")\\s*cm"),
  Pattern.compile("(?:(?:o szerokosci|szerokosc) )("+N+") cm,? (?:o )?(?:glebokosci|glebokosc) ("+N+") cm(?:,? i|,) (?:o )?(?:wysokosci|wysokosc|grubosci|grubosc) ("+N+") cm"),
  Pattern.compile("("+N+") cm szerokosci,? ("+N+") cm glebokosci(?:,? i|,) ("+N+") cm (?:wysokosci|grubosci)"),
  Pattern.compile("(?:o )?srednic[ay] ("+N+") cm(?:,? i|,) (?:o )?wysokosci ("+N+") cm"),
  Pattern.compile("(?:o )?srednic[ay] ("+N+") cm")
 };
 static class Row extends CompositionModel066.Row {String surface;}
 static List<Row> request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  String[] lines=t.split("\\.(?=\\s|$)\\s*");if(lines.length<2||!HEAD.matcher(lines[0]).matches())return null;
  boolean any=false;for(int i=1;i<lines.length;i++)any|=lines[i].contains(" cm");if(!any)return null;if(t.length()>1600)return Collections.emptyList();
  List<Row> rows=new ArrayList<>();String prev=null;Set<String> known=new HashSet<>();
  for(int j=1;j<lines.length;j++){
   String line=lines[j],name=null,parent=null,relation=null,body;
   Matcher m=ROOT.matcher(line);boolean root=m.matches();
   if(root){name=m.group(1);body=m.group(2);}
   else{m=PLACED.matcher(line);if(!m.matches())return Collections.emptyList();relation=m.group(1);parent=m.group(2);body=m.group(3);
    if(Arrays.asList("niej","nim","nia").contains(parent))parent=prev;else if(!known.contains(parent))parent=ALIASES.getOrDefault(parent,parent);
    if(parent==null)return Collections.emptyList();}
   m=DESC.matcher(body);if(!m.matches())return Collections.emptyList();String word=m.group(4),shape=SHAPES.get(word),countstr=m.group(1)==null?"1":COUNTS.get(m.group(1)),explicit=m.group(5),tail=m.group(6);
   if(countstr==null)return Collections.emptyList();int count=Integer.parseInt(countstr);
   if(root){if(explicit!=null&&!name.equals(explicit))return Collections.emptyList();}
   else name=explicit!=null?explicit:Arrays.asList("nogi","noge","noga").contains(word)?"noga":word;
   if(known.contains(name))return Collections.emptyList();Row r=new Row();r.name=name;r.shape=RelationalModel065.shape(shape);r.color=RelationalModel065.color(COLORS.get(m.group(2)));r.surface=MATERIAL.getOrDefault(m.group(3),"solid");
   String rest=null;
   for(int k=0;k<DIMS.length;k++){Matcher q=DIMS[k].matcher(tail);if(!q.lookingAt())continue;
    if(k==4&&!shape.equals("kula"))continue;if(k==3&&!Arrays.asList("walec","stozek").contains(shape))continue;
    r.W=CompositionModel066.num(q.group(1));r.D=k>=3?r.W:CompositionModel066.num(q.group(2));r.H=k==4?r.W:k==3?CompositionModel066.num(q.group(2)):CompositionModel066.num(q.group(3));
    rest=tail.substring(q.end()).trim();break;
   }
   if(rest==null)return Collections.emptyList();
   Matcher q;
   if(root){if(count!=1)return Collections.emptyList();if(GROUND.matcher(rest).matches()){r.kind="ground";r.args=new String[0];}else if((q=RAISED.matcher(rest)).matches()){r.kind="raised";r.args=new String[]{q.group(1)};}else return Collections.emptyList();}
   else if(relation.equals("pod")){q=LEGS.matcher(rest);if(count!=4||!q.matches())return Collections.emptyList();r.kind="legs";r.args=new String[]{parent,q.group(1)};}
   else if(relation.equals("na obu")){if(count!=1||!rest.isEmpty())return Collections.emptyList();r.kind="bridge";r.args=new String[]{parent};}
   else if(relation.equals("na")){
    if(count==1&&rest.isEmpty()){r.kind="top";r.args=new String[]{parent};}
    else if(count==2&&(q=PAIR.matcher(rest)).matches()){r.kind="pair";r.args=new String[]{parent,q.group(1).equals("po lewej i prawej stronie")?"x":"y",q.group(2)};}
    else if(count>=2&&(q=ROW.matcher(rest)).matches()){r.kind="row";r.args=new String[]{countstr,parent,q.group(1).equals("szerokosci")?"x":"y",q.group(2)};}
    else if(count>=3&&(q=RING.matcher(rest)).matches()){r.kind="ring";r.args=new String[]{countstr,parent,q.group(1)};}
    else return Collections.emptyList();
   }else return Collections.emptyList();
   rows.add(r);known.add(name);prev=count==1?name:null;
  }
  if(rows.size()<2||rows.size()>12)return Collections.emptyList();
  List<Row> out=new ArrayList<>();Set<String> done=new HashSet<>();
  while(!rows.isEmpty()){Row ready=null;for(Row r:rows)if(Arrays.asList("ground","raised").contains(r.kind)||done.contains(r.args[Arrays.asList("top","legs","pair","bridge").contains(r.kind)?0:1])){ready=r;break;}if(ready==null)return Collections.emptyList();out.add(ready);done.add(ready.name);rows.remove(ready);}
  return out;
 }
 static AbsoluteModel064.Result build(File cache,List<Row> rows)throws Exception{
  if(rows.isEmpty())throw new IOException(BAD);
  List<CompositionModel066.Row> base=new ArrayList<>(rows);JSONObject r=CompositionModel066.layoutRecipe(base);Map<String,JSONObject> old=new HashMap<>(),next=new LinkedHashMap<>();Map<String,String> bypart=new HashMap<>();
  JSONArray mats=r.getJSONArray("materials");for(int i=0;i<mats.length();i++){JSONObject m=mats.getJSONObject(i);old.put(m.getString("id"),m);}
  for(Row x:rows)bypart.put(x.name,x.surface);JSONArray parts=r.getJSONArray("parts");
  for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);String name=p.getString("name");String group=bypart.containsKey(name)?name:name.substring(0,name.lastIndexOf('_'));String surface=bypart.get(group),original=p.getString("material"),mid=original+"_"+surface;
   if(!next.containsKey(mid)){JSONObject m=new JSONObject(old.get(original).toString());m.put("id",mid).put("texture",surface);if(surface.equals("metal"))m.put("metallic",.65).put("roughness",.4);else if(!surface.equals("solid"))m.put("metallic",0).put("roughness",.72);next.put(mid,m);}p.put("material",mid);}
  JSONArray ms=new JSONArray();for(JSONObject m:next.values())ms.put(m);r.put("materials",ms).put("name","model_z_opisu");
  AbsoluteModel064.Result result=AbsoluteModel064.pack(cache,r);JSONObject report=null;
  try(ZipInputStream z=new ZipInputStream(new ByteArrayInputStream(result.archive))){ZipEntry e;while((e=z.getNextEntry())!=null)if(e.getName().equals("report.json")){ByteArrayOutputStream o=new ByteArrayOutputStream();byte[] b=new byte[1024];int n;while((n=z.read(b))!=-1){if(o.size()+n>10000)throw new IOException(BAD);o.write(b,0,n);}report=new JSONObject(o.toString("UTF-8"));break;}}
  if(report==null)throw new IOException(BAD);JSONArray dims=report.getJSONArray("dimensions_m");String support="";for(Row x:rows)if(x.kind.equals("bridge"))support=" Sprawdziłem wspólny poziom i pełne pokrycie obu prostokątnych podpór.";result.answer=String.format(Locale.ROOT,"Zbudowałem model z opisu: %d części, %.1f × %.1f × %.1f cm, %d trójkątów. Wymiary i rozmieszczenie wynikają z podanych zdań.%s Płyty, deski i nogi to bryły prostokątne; materiały są proceduralne. Rzeczywisty GLB i edytowalna recepta w ZIP. To szkic, nie fotorealizm ani ocena nośności.",report.getInt("parts"),dims.getDouble(0)*100,dims.getDouble(2)*100,dims.getDouble(1)*100,report.getLong("triangles"),support);return result;
 }
}
