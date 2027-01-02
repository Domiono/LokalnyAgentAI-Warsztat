package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
import org.jsoup.Jsoup;
import org.jsoup.nodes.*;
/** Bounded rectangular visible table rows, no network/JS or inferred merged cells. */
final class WebTables055{
 static final int MAX_TABLES=2,MAX_ROWS=8,MAX_COLS=6,MAX_CELL=80;
 static JSONObject json(VisibleEvidence.TableCapture c)throws JSONException{
  JSONArray tables=new JSONArray();for(List<List<String>> table:c.tables){JSONArray rows=new JSONArray();for(List<String> cell:table)rows.put(new JSONArray(cell));tables.put(rows);}
  JSONObject out=new JSONObject().put("tables",tables).put("skipped",c.skipped).put("limited",c.limited);
  if(!c.headerScope075.isEmpty())out.put("header_scope075",new JSONArray(c.headerScope075));return out;
 }
 static boolean requested(String text){return Arrays.asList("pokaz tabele z tej strony","pokaz tabele odczytanej strony","odczytaj tabelki z tej strony").contains(NaturalChat.fold(text).replaceFirst("(?<![ ?!.])[ ?!.]+$",""));}
 static String result(JSONObject a)throws Exception{
  if(a==null||!"web".equals(a.optString("kind"))||a.optJSONObject("table_capture")==null)return "Najpierw odczytaj publiczną stronę, potem poproś o zapisane tabele.";
  String url=a.optString("url");try{PublicWeb.validate(new URI(url));}catch(Exception e){return "Nie potwierdziłem źródła tabel.";}
  JSONObject saved=a.getJSONObject("table_capture");JSONArray tables=saved.optJSONArray("tables");if(tables==null)return "Nie potwierdziłem zapisanych tabel.";
  List<String> out=new ArrayList<>();
  for(int i=0;i<Math.min(MAX_TABLES,tables.length());i++){
   JSONArray rows=tables.optJSONArray(i);if(rows==null||rows.length()<2||rows.length()>MAX_ROWS)continue;
   StringBuilder b=new StringBuilder();int width=-1;boolean ok=true;
   for(int j=0;j<rows.length();j++){JSONArray row=rows.optJSONArray(j);if(row==null||row.length()<2||row.length()>MAX_COLS||(width!=-1&&row.length()!=width)){ok=false;break;}width=row.length();
    List<String> cells=new ArrayList<>();for(int k=0;k<row.length();k++){Object cell=row.opt(k);if(!(cell instanceof String)||((String)cell).length()>MAX_CELL){ok=false;break;}cells.add(((String)cell).replace('|','∣'));}if(!ok)break;
    if(j>0)b.append("\n");b.append(String.join(" | ",cells));
   }if(ok)out.add(b.toString());
  }
  if(out.isEmpty())return "Nie znalazłem prostych, prostokątnych tabel w zapisanym odczycie. Złożone lub dynamiczne tabele mogły zostać pominięte.\nŹródło: "+url;
  StringBuilder b=new StringBuilder("Zapisane tabele (bez ponownego pobierania):");for(int i=0;i<out.size();i++)b.append("\nTabela ").append(i+1).append(":\n").append(out.get(i));
  if(saved.optBoolean("limited")||saved.optInt("skipped")>0)b.append("\nCzęść tabel, wierszy lub dłuższych komórek pominięto.");
  return b.append("\nŹródło: ").append(url).toString();
 }
}
