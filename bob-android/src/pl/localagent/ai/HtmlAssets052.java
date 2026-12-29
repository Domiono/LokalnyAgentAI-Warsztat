package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.jsoup.Jsoup;
import org.jsoup.nodes.Element;
/** Local literal HTML resource references; Jsoup parses text only, no network or JS. */
final class HtmlAssets052{
 interface Exists{boolean file(String path)throws Exception;}
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+(?:zasoby|odwołania|odwolania)\\s+html\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.html)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String[] classify(String path,String ref,Exists exists){
  String v=ref.trim();if(Pattern.compile("(?i)^(?:https?:)?//").matcher(v).find())return new String[]{"zewnętrzny",null};
  if(v.toLowerCase(Locale.ROOT).startsWith("data:"))return new String[]{"osadzony",null};
  if(v.isEmpty()||v.startsWith("/")||v.startsWith("#")||Pattern.compile("^[A-Za-z][A-Za-z0-9+.-]*:").matcher(v).find())return new String[]{"niepotwierdzony",null};
  String clean=v.split("[?#]",2)[0];if(clean.startsWith("./"))clean=clean.substring(2);
  if(!clean.matches("[A-Za-z0-9_. /-]{1,240}"))return new String[]{"niepotwierdzony",null};
  for(String p:clean.split("/",-1))if(p.isEmpty()||p.equals(".")||p.equals(".."))return new String[]{"niepotwierdzony",null};
  int at=path.lastIndexOf('/');String local=(at>=0?path.substring(0,at+1):"")+clean;
  try{return new String[]{exists.file(local)?"istnieje":"brak",local};}catch(Exception e){return new String[]{"niepotwierdzony",null};}
 }
 static String report(String source,String path,Exists exists){
  Map<String,Integer> counts=new LinkedHashMap<>();for(String k:Arrays.asList("istnieje","brak","zewnętrzny","osadzony","niepotwierdzony"))counts.put(k,0);
  List<String> rows=new ArrayList<>();int total=0;boolean limited=false;
  for(Element e:Jsoup.parse(source).select("img[src],script[src],link[href]")){
   String tag=e.normalName(),key="src";
   if(tag.equals("link")){if(!Arrays.asList(e.attr("rel").toLowerCase(Locale.ROOT).split("\\s+")).contains("stylesheet"))continue;key="href";}
   if(total>=60){limited=true;break;}total++;
   String[] r=classify(path,e.attr(key),exists);counts.put(r[0],counts.get(r[0])+1);
   if(r[1]!=null&&rows.size()<12)rows.add("• "+tag+": "+r[1]+" — "+r[0]);
  }
  String out="Zasoby HTML: "+total+"; lokalne istniejące "+counts.get("istnieje")+"; brak "+counts.get("brak")+"; zewnętrzne "+counts.get("zewnętrzny")+"; osadzone "+counts.get("osadzony")+"; niepotwierdzone "+counts.get("niepotwierdzony")+".";
  if(!rows.isEmpty())out+="\n"+String.join("\n",rows);if(limited||counts.get("istnieje")+counts.get("brak")>12)out+="\nKontrola ograniczona.";
  return out+"\nSprawdziłem tylko literały src/href obrazów, skryptów i stylów. Nie otwierałem internetu, nie uruchamiałem HTML ani nie zapisałem zmian.";
 }
}
