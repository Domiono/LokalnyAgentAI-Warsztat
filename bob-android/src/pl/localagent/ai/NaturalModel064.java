package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class NaturalModel064{
 static final String HOLD="Nie zmieniłem modelu. Najpierw utwórz i pokaż w tej rozmowie własny blat na dwóch płytach; nie wracam do przypadkowego wcześniejszego szkicu.";
 static final String BAD="Nie utworzyłem szkicu. Rozumiem prosty blat na dwóch pionowych płytach: podaj szerokość i głębokość blatu, grubość, wysokość spodu oraz grubość i głębokość płyt, z kolorami. Nie zastępuję innych elementów szablonem.";
 static final String N="([0-9]{1,3}(?:[.,][0-9]{1,2})?)",C="(brazowy|brazowe|ciemny|ciemne|czarny|czarne|bialy|biale|szary|szare)";
 static String color(String s){switch(s){case "brazowy":case "brazowe":return "784c29";case "ciemny":case "ciemne":return "333333";case "czarny":case "czarne":return "171717";case "bialy":case "biale":return "e8e8e8";case "szary":case "szare":return "808080";default:return null;}}
 static final Pattern TOP=Pattern.compile(C+" blat (?:o wymiarach )?"+N+"\\s*(?:na|x|×)\\s*"+N+" cm,? (?:gruby na|o grubosci|grubosc) "+N+" cm"),HEIGHT=Pattern.compile("(?:spod blatu|dol blatu) "+N+" cm (?:od podlogi|nad podloga|od ziemi)"),SIDES=Pattern.compile("(?:(?:zamiast nog )?(?:daj|ustaw) (?:po bokach )?|(?:pod blatem )?)(?:dwie|2) "+C+" plyty(?: po bokach)?,? (?:kazda )?"+N+" cm grubosci i "+N+" cm glebokosci"),LEAD=Pattern.compile("(?:zrob|stworz|zbuduj|wymodeluj|przygotuj) (?:mi )?(?:prosty |prosta )?(?:stolik|stol|biurko|lawke|blat na plytach)(?: 3d)?"),EDIT=Pattern.compile("(?:poszerz (?:sam )?blat do|zmien szerokosc blatu na|ustaw szerokosc blatu na) "+N+" cm(?:\\. ?(?:reszte zostaw|reszta bez zmian))?");
 static class Cmd{String mode;String[] top,height,sides;double width;Cmd(String m){mode=m;}}
 static double num(String s){return Double.parseDouble(s.replace(',','.'));}
 static Cmd request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher edit=EDIT.matcher(t);if(edit.matches()){Cmd c=new Cmd("edit");c.width=num(edit.group(1));return c;}
  String[] rows=t.split("\\.(?=\\s|$)\\s*");if(!LEAD.matcher(rows[0]).matches())return null;
  boolean relevant=false;for(int i=1;i<rows.length;i++)if(rows[i].contains("blat")&&rows[i].contains(" cm"))relevant=true;if(!relevant)return null;
  Cmd c=new Cmd("new"),bad=new Cmd("bad");for(int i=1;i<rows.length;i++){
   Matcher m=TOP.matcher(rows[i]);if(m.matches()&&c.top==null){c.top=new String[]{m.group(1),m.group(2),m.group(3),m.group(4)};continue;}
   m=HEIGHT.matcher(rows[i]);if(m.matches()&&c.height==null){c.height=new String[]{m.group(1)};continue;}
   m=SIDES.matcher(rows[i]);if(m.matches()&&c.sides==null){c.sides=new String[]{m.group(1),m.group(2),m.group(3)};continue;}return bad;
  }return c.top!=null&&c.height!=null&&c.sides!=null?c:bad;
 }
 static void need(boolean b,String message)throws IOException{if(!b)throw new IOException(message);}
 static JSONObject build(Cmd c)throws Exception{
  String[] t=c.top,s=c.sides;String h=c.height[0];double W=num(t[1]),D=num(t[2]),T=num(t[3]),H=num(h),P=num(s[1]),Q=num(s[2]);
  need(W>=20&&W<=300&&D>=20&&D<=200&&T>=1.5&&T<=20&&H>=15&&H<=150&&P>=1.5&&P<=20&&Q>=10&&Q<=D&&P<=W*.18,BAD);
  double x=W*.4;List<String[]> rows=Arrays.asList(new String[]{"box","blat",t[1],t[2],t[3],"0","0",h,color(t[0])},new String[]{"box","lewy",s[1],s[2],h,Double.toString(-x),"0","0",color(s[0])},new String[]{"box","prawy",s[1],s[2],h,Double.toString(x),"0","0",color(s[0])});
  return AbsoluteModel064.recipe(rows).put("name","opis_blatu_na_plytach");
 }
 static JSONObject edit(JSONObject source,double width)throws Exception{
  need(width>=20&&width<=300&&source.optString("name").equals("opis_blatu_na_plytach"),HOLD);
  JSONObject r=new JSONObject(CreativeProtocol.validate(source).toString());JSONArray p=r.getJSONArray("parts");need(p.length()==3&&p.getJSONObject(0).getString("name").equals("blat")&&p.getJSONObject(1).getString("name").equals("lewy")&&p.getJSONObject(2).getString("name").equals("prawy"),HOLD);
  JSONObject top=p.getJSONObject(0);JSONArray size=top.getJSONArray("size");need(Math.abs(size.getDouble(0)-width/100.)>1e-8,"Blat ma już tę szerokość.");size.put(0,width/100.);
  double[][] b=SketchParts060.bounds(top);
  for(int k=1;k<3;k++){double[][] q=SketchParts060.bounds(p.getJSONObject(k));boolean fit=Math.abs(b[2][0]-q[2][1])<=1e-8;for(int i=0;i<2;i++)fit&=q[i][0]>=b[i][0]-1e-8&&q[i][1]<=b[i][1]+1e-8;need(fit,"Nie zwężę blatu poza obrys wsporników. Reszta pozostała bez zmian.");}
  return CreativeProtocol.validate(r);
 }
 static AbsoluteModel064.Result handle(File cache,Cmd c,JSONObject a)throws Exception{
  need(!c.mode.equals("bad"),BAD);JSONObject r;String desc,prev=null;
  if(c.mode.equals("new")){r=build(c);desc=String.format(Locale.ROOT,"Z opisu zbudowałem blat i dwie płyty. Płyty umieściłem symetrycznie, środki %.1f cm od osi; kolory przybliżyłem według nazw. ",r.getJSONArray("parts").getJSONObject(2).getJSONArray("position").getDouble(0)*100);}
  else{need(a!=null&&a.optBoolean("natural_model064"),HOLD);LocalBlender059.bytes(a);prev=LocalBlender059.revision(a);r=edit(a.getJSONObject("recipe"),c.width);desc=String.format(Locale.ROOT,"Zmieniłem tylko szerokość blatu na %.1f cm. Obie płyty i materiały pozostały bez zmian. ",c.width);}
  AbsoluteModel064.Result result=AbsoluteModel064.pack(cache,r);result.anchor.put("natural_model064",true);if(prev!=null)result.anchor.put("previous_sketch",prev);JSONObject top=r.getJSONArray("parts").getJSONObject(0);JSONArray size=top.getJSONArray("size"),position=top.getJSONArray("position");
  result.answer=desc+String.format(Locale.ROOT,"Wymiary modelu %.1f × %.1f × %.1f cm. Uproszczony szkic, nie fotorealizm ani obliczenie nośności. Rzeczywisty GLB w ZIP.",size.getDouble(0)*100,size.getDouble(1)*100,(position.getDouble(2)+size.getDouble(2)/2)*100);return result;
 }
}
