package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Read only one to three explicitly selected, previously shown public results. */
final class ResearchSelect059 {
 static int[] request(String s){
  if(s==null||s.length()>120)return null;
  String t=ResearchPolicy.fold(s).replaceFirst("[ .!?]+$","");
  Matcher m=Pattern.compile("(?:(?:prosze|teraz|a teraz|to)[ ,:]+)*(?:przeczytaj|sprawdz|przejrzyj)\\s+(?:wyniki|wynik)\\s+([0-9]+(?:\\s*(?:,|i|oraz)\\s*[0-9]+){0,4})(?:\\s+i\\s+(?:podsumuj|porownaj je))?").matcher(t);
  if(!m.matches())return null;
  Matcher nums=Pattern.compile("[0-9]+").matcher(m.group(1));ArrayList<Integer> a=new ArrayList<>();Set<Integer> set=new HashSet<>();
  try{while(nums.find()){int n=Integer.parseInt(nums.group());if(n<1||n>5||!set.add(n)||a.size()==3)return new int[0];a.add(n);}}catch(NumberFormatException e){return new int[0];}
  int[] out=new int[a.size()];for(int i=0;i<out.length;i++)out[i]=a.get(i);return out;
 }
 static JSONObject saved(JSONObject anchor,int[] ids){
  try{if(anchor==null||ids==null||ids.length<1||ids.length>3||!"search".equals(anchor.optString("kind"))||!Arrays.asList("web","wiki","github","stack","crossref").contains(anchor.optString("scope","web")))return null;
   String query=PublicSearchPolicy.check(anchor.getString("query"));JSONArray rows=anchor.getJSONArray("links"),chosen=new JSONArray();Set<String> urls=new HashSet<>();Set<Integer> indices=new HashSet<>();
   for(int n:ids){if(n<1||n>5||!indices.add(n))return null;JSONObject row=rows.getJSONObject(n-1);if(!(row.opt("url") instanceof String))return null;String url=row.getString("url");PublicWeb.validate(new URI(url));if(!urls.add(url))return null;chosen.put(row);}
   return new JSONObject().put("query",query).put("provider","Wybrane zapisane publiczne wyniki (bez ponownego wyszukiwania)").put("links",chosen);
  }catch(Exception e){return null;}
 }
}
