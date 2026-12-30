package pl.localagent.ai;
import java.net.URI;
import java.util.regex.*;
import org.json.*;
/** Spreadsheet-safe quoted CSV of one bounded saved public table. */
final class WebTableExport055{
 static Integer requested(String text){Matcher m=Pattern.compile("(?:zapisz|eksportuj|pobierz) tabele(?: nr\\.?)? (1|2) (?:jako|do) csv[.!?]*").matcher(NaturalChat.fold(text));return m.matches()?Integer.parseInt(m.group(1)):null;}
 static String data(JSONObject a,int index)throws Exception{
  if(a==null||!"web".equals(a.optString("kind"))||index<1||index>2)return null;try{PublicWeb.validate(new URI(a.optString("url")));}catch(Exception e){return null;}
  JSONObject capture=a.optJSONObject("table_capture");JSONArray tables=capture==null?null:capture.optJSONArray("tables");JSONArray rows=tables==null?null:tables.optJSONArray(index-1);
  if(rows==null||rows.length()<2||rows.length()>8)return null;
  StringBuilder b=new StringBuilder("\ufeff");int width=-1;
  for(int j=0;j<rows.length();j++){JSONArray row=rows.optJSONArray(j);if(row==null||row.length()<2||row.length()>6||(width!=-1&&width!=row.length()))return null; width=row.length();
   for(int k=0;k<row.length();k++){Object cell=row.opt(k);if(!(cell instanceof String)||((String)cell).length()>80)return null;String v=((String)cell).replaceAll("\\s+"," ").trim();
    String lead=v.replaceFirst("^[\\p{Z}\\p{C}\\s]+","");if(!lead.isEmpty()&&"=+-@".indexOf(lead.charAt(0))>=0)v="'"+v;
    if(k>0)b.append(';');b.append('"').append(v.replace("\"","\"\"")).append('"');
   }b.append("\r\n");
  }return b.toString();
 }
}
