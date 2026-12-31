package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import java.text.Normalizer;
import org.json.*;
/** Exact question-scoped user exclusion, no global truth claim or automatic source filtering. */
final class SourceRejection069{
 static final String KEY="source_rejection069",BAD="Nie potwierdziłem publicznego pytania lub rzeczywiście odczytanego źródła. Nie zmieniłem lokalnych odrzuceń.",STALE="Pamięć odrzuconych źródeł zmieniła się podczas kontroli. Nie potwierdzam wyniku.",MISSING="Nie mam aktywnych odrzuconych źródeł dla dokładnie tego pytania. Zwykłe wyszukiwanie pozostaje bez zmian.";
 static final long TTL=30L*86400000L;
 static class Command{String mode,query;int index;Command(String m,String q,int i){mode=m;query=q;index=i;}}
 static Command request(String text){
  if(text==null||text.length()>260)return null;String t=text.trim().replaceFirst("[.!?]+$","");
  Matcher m=Pattern.compile("(?iu)(?:odrzu[ćc]|pomi[ńn]) [źz]r[óo]d[łl]o S?([1-9]) dla tego pytania").matcher(t);
  if(m.matches())return new Command("reject",null,Integer.parseInt(m.group(1)));
  if(NaturalChat.fold(t).equals("ponow bez odrzuconych zrodel"))return new Command("repeat",null,0);
  m=Pattern.compile("(?iu)przeszukaj internet (.+) bez odrzuconych [źz]r[óo]de[łl]").matcher(t);
  if(m.matches())return new Command("repeat",m.group(1),0);
  m=Pattern.compile("(?iu)usu[ńn] odrzucenia [źz]r[óo]de[łl] dla (.+)").matcher(t);
  return m.matches()?new Command("clear",m.group(1),0):null;
 }
 static String topic(String q){
  if(q==null||PersonalMemory.sensitive(q)||!ProjectReadPolicy.scrub(q).equals(q))return null;q=ResearchRefine061.safe(q);if(q==null)return null;
  try{return ExampleMemory059.digest("source-question069\n"+Normalizer.normalize(q,Normalizer.Form.NFC).toLowerCase(Locale.ROOT).replaceAll("\\s+"," ").trim());}catch(Exception e){return null;}
 }
 static String context(JSONObject a){
  if(a==null||!"research".equals(a.optString("kind"))||!"web".equals(a.optString("research_provider061","web")))return null;
  for(String k:Arrays.asList("research_site","research_direct","research_bundle","verification_claim066"))if(a.has(k))return null;
  String q=a.optString("research_query",null);return topic(q)==null?null:q;
 }
 static String canonical(String url)throws Exception{
  if(!SourceMemory067.safeUrl(url))throw new java.io.IOException(BAD);
  URI u=new URI(url);return "https://"+u.getHost().toLowerCase(Locale.ROOT)+PublicWeb.validate(u);
 }
 static JSONObject load(String raw)throws Exception{
  SourceMemory067.need(raw!=null&&raw.length()<=50000);JsonFormat052.validate(raw);JSONObject d=new JSONObject(raw);SourceMemory067.need(d.length()<=40);
  Iterator<String> keys=d.keys();while(keys.hasNext()){
   String k=keys.next();JSONArray r=d.getJSONArray(k);
   SourceMemory067.need(r.length()==5&&r.get(0) instanceof String&&ExampleMemory059.SHA.matcher(r.getString(0)).matches()&&r.get(1) instanceof String&&canonical(r.getString(1)).equals(r.getString(1))&&k.equals(ExampleMemory059.digest(r.getString(0)+"\n"+r.getString(1)))&&SourceMemory067.validStamp(r.get(2))&&SourceMemory067.validStamp(r.get(3))&&r.getLong(3)>=r.getLong(2)&&r.get(4) instanceof String&&ExampleMemory059.SHA.matcher(r.getString(4)).matches());
  }return d;
 }
 static boolean active(JSONArray r,long now)throws Exception{return now>=r.getLong(3)&&now-r.getLong(3)<TTL;}
 static class Result{String text,updated,query;Set<String> excluded;Result(String t,String u,String q,Set<String> e){text=t;updated=u;query=q;excluded=e;}Result(String t,String u){this(t,u,null,null);}Result(String t){this(t,null);}}
 static Result apply(String raw,Command cmd,JSONObject anchor,long now)throws Exception{
  JSONObject data=load(raw);
  if(cmd.mode.equals("reject")){
   String q=context(anchor),key=topic(q);JSONObject r=ResearchRefresh054.target(anchor,cmd.index);SourceMemory067.need(key!=null&&r!=null&&SourceMemory067.validStamp(r.opt("read_at_epoch_ms"))&&r.getLong("read_at_epoch_ms")<=now);
   List<String> quotes=ResearchAudit059.quoted(r);SourceMemory067.need(!quotes.isEmpty());String url=canonical(r.getString("url")),id=ExampleMemory059.digest(key+"\n"+url);
   JSONObject kept=new JSONObject();Iterator<String> keys=data.keys();while(keys.hasNext()){String k=keys.next();JSONArray v=data.getJSONArray(k);if(active(v,now))kept.put(k,v);}
   if(!kept.has(id)&&kept.length()>=40)return new Result("Pamięć odrzuceń pełna. Usuń odrzucenia dla niepotrzebnego pytania.");
   kept.put(id,new JSONArray().put(key).put(url).put(r.getLong("read_at_epoch_ms")).put(now).put(ExampleMemory059.digest(quotes.get(0))));
   String updated=kept.toString();load(updated);
   return new Result("Zapamiętałem odrzucenie tego publicznego adresu na 30 dni dla dokładnie tego pytania. To Twój wybór, nie dowód fałszu. Napisz „Ponów bez odrzuconych źródeł”, by wyszukać z tym wyłączeniem. Zwykłe wyszukiwanie pozostaje bez zmian.",updated);
  }
  String q=cmd.query==null?context(anchor):cmd.query,key=topic(q);if(key==null)return new Result(BAD);
  JSONObject kept=new JSONObject();Set<String> excluded=new LinkedHashSet<>();Iterator<String> keys=data.keys();while(keys.hasNext()){
   String k=keys.next();JSONArray r=data.getJSONArray(k);
   if(key.equals(r.getString(0))){if(active(r,now))excluded.add(r.getString(1));}else kept.put(k,r);
  }
  if(cmd.mode.equals("clear")){String updated=kept.toString();load(updated);return new Result("Usunąłem odrzucenia dla dokładnie tego pytania. Zwykłe źródła ponownie dostępne.",updated);}
  if(excluded.isEmpty())return new Result(MISSING);
  return new Result(null,null,ResearchRefine061.safe(q),excluded);
 }
 static boolean validResult(PublicResearch.Result r,Set<String> excluded)throws Exception{
  for(int i=0;i<r.links.length();i++)if(excluded.contains(canonical(r.links.getString(i))))return false;
  for(int i=0;i<r.readSources.length();i++)if(excluded.contains(canonical(r.readSources.getJSONObject(i).getString("url"))))return false;
  return true;
 }
 static String prefix(int n){return "Powtórne publiczne wyszukiwanie z Twoim wyłączeniem: "+n+" zapisanych adresów dla dokładnie tego pytania. To preferencja, nie ocena prawdziwości.\n";}
}
