package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;

final class RelationalModel065 {
 static final String HELP="Opisz 2–12 części w kolejności, np. Zbuduj model 3D z części: niebieska bryła podstawa 50x40x5 cm na ziemi; czerwony walec kolumna 20x20x35 cm na środku części podstawa; żółta kula ozdoba 15x15x15 cm na części kolumna. Możesz użyć 'obok z lewej strony', 'obok z prawej strony', 'przed', 'za' i nazwy już opisanej części. Nie potrzebujesz współrzędnych.";
 static final String BAD="Nie utworzyłem szkicu: sprawdź nazwy, wymiary, położenie względem wcześniej nazwanych części oraz brak nakładania. Oryginały bez zmian.";
 static final String N="[0-9]{1,3}(?:[.,][0-9]{1,2})?",ID="[a-z0-9_-]{1,32}";
 static final Pattern LEAD=Pattern.compile("(?:zrob|stworz|zbuduj|wymodeluj) (?:mi )?(?:wlasny )?model 3d z czesci\\s*:");
 static final Pattern PART=Pattern.compile("(bialy|biala|czarny|czarna|szary|szara|czerwony|czerwona|niebieski|niebieska|zielony|zielona|brazowy|brazowa|zolty|zolta) (bryla|prostopadloscian|box|walec|kula|stozek) ("+ID+") ("+N+")\\s*[x×]\\s*("+N+")\\s*[x×]\\s*("+N+") cm (na ziemi|na srodku|na|obok z lewej strony|obok z prawej strony|przed|za)(?: (?:czesci )?("+ID+"))?");
 static String color(String s){switch(s){case "bialy":case "biala":return "e8e8e8";case "czarny":case "czarna":return "171717";case "szary":case "szara":return "808080";case "czerwony":case "czerwona":return "bb3030";case "niebieski":case "niebieska":return "285bb8";case "zielony":case "zielona":return "327d44";case "brazowy":case "brazowa":return "784c29";case "zolty":case "zolta":return "dbb52c";default:throw new IllegalArgumentException(BAD);}}
 static String shape(String s){return Arrays.asList("bryla","prostopadloscian","box").contains(s)?"box":s;}
 static List<String[]> request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher start=LEAD.matcher(t);if(!start.lookingAt())return null;
  if(t.length()>1800)return Collections.emptyList();
  String[] rows=t.substring(start.end()).trim().split(";",-1);if(rows.length<2||rows.length>12)return Collections.emptyList();
  List<String[]> out=new ArrayList<>();for(String row:rows){Matcher m=PART.matcher(row.trim());if(!m.matches())return Collections.emptyList();String[] a=new String[m.groupCount()];for(int i=0;i<a.length;i++)a[i]=m.group(i+1);out.add(a);}return out;
 }
 static double num(String x){return Double.parseDouble(x.replace(',','.'));}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static AbsoluteModel064.Result build(File cache,List<String[]> rows)throws Exception{
  need(rows.size()>=2&&rows.size()<=12);
  Map<String,double[]> placed=new HashMap<>();Map<String,String> shapes=new HashMap<>();List<String[]> absolute=new ArrayList<>();
  for(String[] r:rows){
   String name=r[2],relation=r[6],parent=r[7],sh=shape(r[1]);double W=num(r[3]),D=num(r[4]),H=num(r[5]),x=0,y=0,z=0;
   need(!placed.containsKey(name)&&W>=1.5&&W<=400&&D>=1.5&&D<=400&&H>=1.5&&H<=400);
   if(relation.equals("na ziemi"))need(parent==null&&placed.isEmpty());
   else{
    need(parent!=null&&placed.containsKey(parent));double[] p=placed.get(parent);x=p[3];y=p[4];z=p[5];
    if(relation.startsWith("na")){need(W<=p[0]&&D<=p[1]&&Arrays.asList("box","walec").contains(shapes.get(parent)));z+=p[2];}
    else{
     need(z==0);
     switch(relation){case "obok z lewej strony":x-=(W+p[0])/2;break;case "obok z prawej strony":x+=(W+p[0])/2;break;case "przed":y-=(D+p[1])/2;break;case "za":y+=(D+p[1])/2;break;default:throw new IOException(BAD);}
    }
   }
   placed.put(name,new double[]{W,D,H,x,y,z});shapes.put(name,sh);
   absolute.add(new String[]{sh,name,r[3],r[4],r[5],Double.toString(x),Double.toString(y),Double.toString(z),color(r[0])});
  }
  JSONObject recipe=AbsoluteModel064.recipe(absolute).put("name","model_z_relacji");
  AbsoluteModel064.Result result=AbsoluteModel064.pack(cache,recipe);
  result.answer="Utworzyłem własny szkic z "+rows.size()+" części, z położenia opisanego względem innych części. Rzeczywisty GLB i podgląd; osobne bryły, bez oceny nośności i fotorealizmu.";
  return result;
 }
}
