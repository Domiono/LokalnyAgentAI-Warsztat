package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class CompositionModel066 {
 static final String HELP="Zbuduj model 3D z układu: brązowa bryła blat 80x50x4 cm na wysokości 70 cm; czarna bryła noga 5x5x70 cm pod czterema narożnikami blat odsuń 3 cm; czerwony walec kubek 10x10x15 cm na środku blat. Możesz również opisać grupę: w rzędzie 3 na części blat wzdłuż X odstęp 20 cm albo w okręgu 6 na części blat promień 15 cm. Podaj wymiary, nazwę i kolor każdej grupy; maks. 12 końcowych brył.";
 static final String BAD="Nie utworzyłem modelu z układu. Sprawdź najwyżej 12 brył, nazwy, wymiary, miejsca na płaskiej prostokątnej podstawie, odstępy, brak przenikania i podparcie podwyższonej podstawy. Oryginały bez zmian.",N="[0-9]{1,3}(?:[.,][0-9]{1,2})?",ID="[a-z0-9_-]{1,25}";
 static final Pattern LEAD=Pattern.compile("(?:zrob|stworz|zbuduj|wymodeluj) (?:mi )?(?:wlasny )?model 3d z ukladu\\s*:");
 static final Pattern PART=Pattern.compile("(bialy|biala|czarny|czarna|szary|szara|czerwony|czerwona|niebieski|niebieska|zielony|zielona|brazowy|brazowa|zolty|zolta) (bryla|prostopadloscian|box|walec|kula|stozek) ("+ID+") ("+N+")\\s*[x×]\\s*("+N+")\\s*[x×]\\s*("+N+") cm (.+)");
 static final String[] kinds={"ground","raised","top","legs","row","ring","pair","bridge"};
 static final Pattern[] relations={Pattern.compile("na ziemi"),Pattern.compile("na wysokosci ("+N+") cm"),Pattern.compile("na (?:srodku )?(?:czesci )?("+ID+")"),Pattern.compile("pod czterema naroznikami (?:czesci )?("+ID+") odsun ("+N+") cm"),Pattern.compile("w rzedzie ([2-8]) na (?:czesci )?("+ID+") wzdluz ([xy]) odstep ("+N+") cm"),Pattern.compile("w okregu ([3-8]) na (?:czesci )?("+ID+") promien ("+N+") cm"),Pattern.compile("po dwoch stronach (?:czesci )?("+ID+") wzdluz ([xy]) odsun ("+N+") cm"),Pattern.compile("na obu (?:czesciach )?("+ID+")")};
 static class Row{String name,shape,color,kind;double W,D,H;String[] args;}
 static List<Row> request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");Matcher lead=LEAD.matcher(t);if(!lead.lookingAt())return null;if(t.length()>1600)return Collections.emptyList();
  List<Row> out=new ArrayList<>();for(String r:t.substring(lead.end()).trim().split(";",-1)){Matcher m=PART.matcher(r.trim());if(!m.matches())return Collections.emptyList();Row x=new Row();x.color=RelationalModel065.color(m.group(1));x.shape=RelationalModel065.shape(m.group(2));x.name=m.group(3);x.W=num(m.group(4));x.D=num(m.group(5));x.H=num(m.group(6));for(int i=0;i<relations.length;i++){Matcher q=relations[i].matcher(m.group(7));if(q.matches()){x.kind=kinds[i];x.args=new String[q.groupCount()];for(int j=0;j<x.args.length;j++)x.args[j]=q.group(j+1);break;}}if(x.kind==null)return Collections.emptyList();out.add(x);}return out;
 }
 static double num(String s){return Double.parseDouble(s.replace(',','.'));}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String f(double v){return String.format(Locale.ROOT,"%.4f",v);}
 static class Placement{double W,D,H,x,y,z;String shape;Placement(Row r,double x,double y,double z){W=r.W;D=r.D;H=r.H;this.x=x;this.y=y;this.z=z;shape=r.shape;}}
 static void fit(Row r,Placement p,double x,double y)throws IOException{need(Math.abs(x-p.x)+r.W/2<=p.W/2+1e-8&&Math.abs(y-p.y)+r.D/2<=p.D/2+1e-8);}
 static void place(List<String[]> a,Map<String,Placement> placed,Set<String> groups,Row r,String name,double x,double y,double z)throws IOException{
  need(!placed.containsKey(name)&&a.size()<12&&(name.equals(r.name)||!groups.contains(name)));x=num(f(x));y=num(f(y));z=num(f(z));placed.put(name,new Placement(r,x,y,z));a.add(new String[]{r.shape,name,f(r.W),f(r.D),f(r.H),f(x),f(y),f(z),r.color});
 }
 static JSONObject layoutRecipe(List<Row> rows)throws Exception{
  need(rows.size()>=2&&rows.size()<=12);Map<String,Placement> placed=new HashMap<>();Set<String> groups=new HashSet<>();Map<String,String[]> pairs=new HashMap<>();List<String[]> a=new ArrayList<>();String root=null;boolean supported=false;
  for(Row r:rows){
   need(groups.add(r.name)&&!placed.containsKey(r.name)&&r.W>=1.5&&r.W<=400&&r.D>=1.5&&r.D<=400&&r.H>=1.5&&r.H<=400);
   if(r.kind.equals("ground")||r.kind.equals("raised")){need(root==null);root=r.name;double z=r.kind.equals("ground")?0:num(r.args[0]);supported=z==0;place(a,placed,groups,r,r.name,0,0,z);continue;}
   if(r.kind.equals("bridge")){
    String[] pair=pairs.get(r.args[0]);need(pair!=null&&r.shape.equals("box"));
    Placement l=placed.get(pair[0]),right=placed.get(pair[1]),base=placed.get(pair[2]);need(Math.abs(l.z+l.H-right.z-right.H)<=1e-7);
    double lx=Math.min(l.x-l.W/2,right.x-right.W/2),hx=Math.max(l.x+l.W/2,right.x+right.W/2),ly=Math.min(l.y-l.D/2,right.y-right.D/2),hy=Math.max(l.y+l.D/2,right.y+right.D/2);
    double x=(lx+hx)/2,y=(ly+hy)/2;
    need(r.W>=hx-lx-1e-8&&r.D>=hy-ly-1e-8);fit(r,base,x,y);place(a,placed,groups,r,r.name,x,y,l.z+l.H);continue;
   }
   String parent=Arrays.asList("top","legs","pair").contains(r.kind)?r.args[0]:r.args[1];Placement p=placed.get(parent);need(p!=null&&p.shape.equals("box"));
   switch(r.kind){
    case "top":fit(r,p,p.x,p.y);place(a,placed,groups,r,r.name,p.x,p.y,p.z+p.H);break;
    case "legs":
     double inset=num(r.args[1]),ox=p.W/2-r.W/2-inset,oy=p.D/2-r.D/2-inset;need(ox>0&&oy>0&&Math.abs(r.H-p.z)<=1e-7&&parent.equals(root)&&Arrays.asList("box","walec").contains(r.shape));
     int k=0;for(int sy:new int[]{-1,1})for(int sx:new int[]{-1,1}){double x=p.x+sx*ox,y=p.y+sy*oy;fit(r,p,x,y);place(a,placed,groups,r,r.name+"_"+(++k),x,y,0);}supported=true;break;
    case "pair":
     String axis=r.args[1];double edge=num(r.args[2]),offset=(axis.equals("x")?p.W/2-r.W/2:p.D/2-r.D/2)-edge;
     need(r.shape.equals("box")&&Arrays.asList("x","y").contains(axis)&&edge>=0&&2*offset>(axis.equals("x")?r.W:r.D)+1e-8);
     String[] members={r.name+"_1",r.name+"_2",parent};for(int i=0;i<2;i++){int sign=i==0?-1:1;double x=p.x+(axis.equals("x")?sign*offset:0),y=p.y+(axis.equals("y")?sign*offset:0);fit(r,p,x,y);place(a,placed,groups,r,members[i],x,y,p.z+p.H);}pairs.put(r.name,members);break;
    case "row":case "ring":
     int count=Integer.parseInt(r.args[0]);double pitch=num(r.args[r.args.length-1]);need(pitch>0);
     for(int i=0;i<count;i++){double x,y;if(r.kind.equals("row")){double off=(i-(count-1)/2.)*pitch;x=p.x+(r.args[2].equals("x")?off:0);y=p.y+(r.args[2].equals("y")?off:0);}else{double angle=2*Math.PI*i/count;x=p.x+pitch*Math.cos(angle);y=p.y+pitch*Math.sin(angle);}fit(r,p,x,y);place(a,placed,groups,r,r.name+"_"+(i+1),x,y,p.z+p.H);}break;
    default:throw new IOException(BAD);
   }
  }
  need(supported);return AbsoluteModel064.recipe(a).put("name","model_z_ukladu");
 }
 static AbsoluteModel064.Result build(File cache,List<Row> rows)throws Exception{
  JSONObject recipe=layoutRecipe(rows);AbsoluteModel064.Result result=AbsoluteModel064.pack(cache,recipe);
  // Actual triangle count is in the archive's verified report; avoid a second model generation.
  long triangles=0;try(java.util.zip.ZipInputStream z=new java.util.zip.ZipInputStream(new ByteArrayInputStream(result.archive))){java.util.zip.ZipEntry e;while((e=z.getNextEntry())!=null)if(e.getName().equals("report.json")){ByteArrayOutputStream b=new ByteArrayOutputStream();byte[] buf=new byte[1024];int n;while((n=z.read(buf))!=-1){if(b.size()+n>10000)throw new IOException(BAD);b.write(buf,0,n);}triangles=new JSONObject(b.toString("UTF-8")).getLong("triangles");break;}}
  need(triangles>0);result.answer="Utworzyłem własny model z układu: "+recipe.getJSONArray("parts").length()+" części, "+triangles+" trójkątów. Grupy rozwinięte do osobnych brył; sprawdzone obwiednie, rozmieszczenie i kontakt podstawy. ZIP z GLB, podglądem i edytowalną receptą do Blendera. To szkic, nie ocena nośności.";return result;
 }
}
