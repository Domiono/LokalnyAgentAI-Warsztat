package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact saved text-version graph, bounded to current history; no model. */
final class TextVersions067{
 static final String MISSING="Nie mam potwierdzonego tekstu z wersjami w bieżącym kontekście. Wróć do ostatniego tekstu lub wklej go do redakcji.",SELECT="Wybierz numer z właśnie pokazanej listy wersji tekstu.";
 static final Pattern PICK=Pattern.compile("(?:wroc do|przywroc|wybierz|pokaz) (?:wersji|wersje|wersja) (?:tekstu )?(?:nr )?([1-9][0-9]?)");
 static Integer request(String text){
  if(text==null||text.length()>200)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  if(Arrays.asList("pokaz wersje tekstu","pokaz wersje tego tekstu","pokaz historie wersji tekstu","jakie wersje tekstu mamy","jakie mam wersje tekstu").contains(t))return 0;
  Matcher m=PICK.matcher(t);if(m.matches())return Integer.parseInt(m.group(1));return t.matches("^(?:wroc do|przywroc|wybierz|pokaz) (?:wersji|wersje|wersja) tekstu\\b.*")?-1:null;
 }
 static String key(TextWorkshop065.Draft d)throws Exception{return TextWorkshop065.digest(d.text)+":"+TextWorkshop065.version(d.anchor);}
 static List<TextWorkshop065.Draft> ancestry(JSONArray h,TextWorkshop065.Draft d)throws Exception{
  ArrayList<TextWorkshop065.Draft> chain=new ArrayList<>();Set<String> seen=new HashSet<>();
  while(d!=null&&chain.size()<20){if(TextWorkshop065.version(d.anchor)==null||!seen.add(key(d)))break;chain.add(d);
   String p=d.anchor.optString("previous_digest065");if(p.isEmpty())break;d=TextWorkshop065.find(h,p,d.anchor.optString("previous_version065",null));}
  return chain;
 }
 static List<TextWorkshop065.Draft> available(JSONArray h,TextWorkshop065.Draft current)throws Exception{
  List<TextWorkshop065.Draft> chain=ancestry(h,current);if(chain.isEmpty())return chain;
  TextWorkshop065.Draft root=chain.get(chain.size()-1);
  if(TextWorkshop065.version(root.anchor).isEmpty()||!root.anchor.optString("previous_digest065").isEmpty()){
   Collections.reverse(chain);return chain.subList(Math.max(0,chain.size()-8),chain.size());}
  int floor=Math.max(0,h.length()-40);
  for(int i=h.length()-1;i>=floor;i--){JSONObject row=h.optJSONObject(i);if(row!=null&&row.optBoolean("context_reset")){floor=i+1;break;}}
  List<TextWorkshop065.Draft> result=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(int i=floor;i<h.length();i++){JSONObject row=h.optJSONObject(i);if(row==null||!"assistant".equals(row.optString("role")))continue;
   JSONObject a=row.optJSONObject("anchor");String t=row.optString("content",null);if(a==null||!"writing".equals(a.optString("kind"))||!TextWorkshop065.valid(t)||TextWorkshop065.version(a)==null)continue;
   TextWorkshop065.Draft d=new TextWorkshop065.Draft(t,a);String k=key(d);if(seen.contains(k))continue;
   List<TextWorkshop065.Draft> parents=ancestry(h,d);if(!parents.isEmpty()&&key(parents.get(parents.size()-1)).equals(key(root))){seen.add(k);result.add(d);}}
  if(result.size()>8){result=new ArrayList<>(result.subList(result.size()-8,result.size()));boolean found=false;for(TextWorkshop065.Draft d:result)if(key(d).equals(key(current)))found=true;if(!found){result.remove(0);result.add(0,current);}}
  return result;
 }
 static TextWorkshop065.Result apply(JSONArray history,JSONObject a,int n)throws Exception{
  TextWorkshop065.Draft current=TextWorkshop065.current(history,a);if(current==null)return new TextWorkshop065.Result(MISSING,null);
  JSONObject marker=TextWorkshop065.repairAnchor(current);List<TextWorkshop065.Draft> versions=available(history,current);
  if(n==0){if(versions.isEmpty())return new TextWorkshop065.Result(MISSING,marker);
   StringBuilder b=new StringBuilder("Zachowane wersje tego tekstu:");JSONArray entries=new JSONArray();int i=0;
   for(TextWorkshop065.Draft d:versions){String p=d.text.replaceAll("\\s+"," ").trim();if(p.codePointCount(0,p.length())>60)p=p.substring(0,p.offsetByCodePoints(0,60));
    entries.put(new JSONArray().put(TextWorkshop065.digest(d.text)).put(TextWorkshop065.version(d.anchor)));b.append("\n").append(++i).append(". ").append(p).append(" (").append(d.text.codePointCount(0,d.text.length())).append(" znaków)").append(key(d).equals(key(current))?" (aktualna)":"");}
   b.append("\nNapisz „Wróć do wersji tekstu 1” lub podaj inny numer z listy.");return new TextWorkshop065.Result(b.toString(),marker.put("text_versions067",entries));
  }
  JSONArray rows=a.optJSONArray("text_versions067");if(rows==null||n<1||n>rows.length()||rows.length()>8)return new TextWorkshop065.Result(SELECT,marker);
  JSONArray wanted=rows.optJSONArray(n-1);if(wanted==null||wanted.length()!=2)return new TextWorkshop065.Result(SELECT,marker);
  TextWorkshop065.Draft picked=TextWorkshop065.find(history,wanted.optString(0),wanted.optString(1));
  if(picked!=null)for(TextWorkshop065.Draft d:versions)if(key(d).equals(key(picked)))return new TextWorkshop065.Result(picked.text,picked.anchor);
  return new TextWorkshop065.Result(SELECT,marker);
 }
}
