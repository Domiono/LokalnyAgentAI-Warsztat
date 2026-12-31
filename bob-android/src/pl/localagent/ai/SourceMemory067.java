package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
/** User-selected persistent public evidence. Offline recall is historical; only explicit refresh fetches. */
final class SourceMemory067{
 static final String KEY="source_memory067",BAD="Nie zapisałem źródła. Wybierz numer rzeczywiście odczytanego źródła z ostatniego publicznego badania, krótką nazwę i okres 1, 7 albo 30 dni.",MISSING="Nie mam zapamiętanego publicznego źródła o tej nazwie.",STALE="Pamięć źródeł zmieniła się podczas odczytu. Nie zapisałem wyniku.",FAILED="Nie potwierdziłem ponownego odczytu zapamiętanego źródła. Zachowuję poprzedni zapis i jego czas; nie ponawiam automatycznie.";
 static final long DAY=86400000L;static final int CAP=32768;
 static class Command{final String mode,name;final int index,days;Command(String m,String n,int i,int d){mode=m;name=n;index=i;days=d;}}
 static boolean validName(String s){return s!=null&&s.matches("[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,39}")&&s.equals(s.trim().replaceAll("\\s+"," "))&&!PersonalMemory.sensitive(s)&&ProjectReadPolicy.scrub(s).equals(s);}
 static Command request(String text){
  if(text==null||text.length()>240)return null;String t=text.trim().replaceAll("[.!?]+$",""),f=NaturalChat.fold(t);
  Matcher m=Pattern.compile("(?iu)(zapami[ęe]taj|zast[ąa]p) [źz]r[óo]d[łl]o\\s+S?([1-9])\\s+jako\\s+(.+?)(?:\\s+na\\s+(\\d{1,2})\\s+dni)?").matcher(t);
  if(m.matches())return new Command(NaturalChat.fold(m.group(1)).equals("zastap")?"replace":"save",m.group(3).trim(),Integer.parseInt(m.group(2)),m.group(4)==null?7:Integer.parseInt(m.group(4)));
  m=Pattern.compile("(?iu)(poka[żz]|od[śs]wie[żz]|usu[ńn]) zapami[ęe]tane [źz]r[óo]d[łl]o\\s+(.+)").matcher(t);
  if(m.matches()){String verb=NaturalChat.fold(m.group(1));return new Command(verb.equals("pokaz")?"show":verb.equals("usun")?"drop":"refresh",m.group(2).trim(),0,0);}
  if(f.equals("pokaz zapamietane zrodla"))return new Command("list",null,0,0);
  if(Pattern.compile("^(?:zapamietaj|zastap) zrodlo\\b|^(?:pokaz|odswiez|usun) zapamietane zrodlo\\b").matcher(f).find())return new Command("bad",null,0,0);
  return null;
 }
 static boolean safeUrl(String url){try{if(url==null||url.length()>800||PersonalMemory.sensitive(url)||!ProjectReadPolicy.scrub(url).equals(url))return false;PublicWeb.validate(new URI(url));return true;}catch(Exception e){return false;}}
 static boolean validStamp(Object value){if(!(value instanceof Integer||value instanceof Long))return false;long n=((Number)value).longValue();return n>0&&n<4102444800000L;}
 static String preview(String quote){
  if(quote==null||PersonalMemory.sensitive(quote)||!ProjectReadPolicy.scrub(quote).equals(quote)||Pattern.compile("\\b(?:ignoruj|ignore|wykonaj|execute|wyslij|send|haslo|password|token|secret|logowanie)\\b").matcher(NaturalChat.fold(quote)).find())return null;
  String[] words=quote.trim().split("\\s+");String text=String.join(" ",Arrays.copyOf(words,Math.min(words.length,15)));
  if(text.length()>160){text=text.substring(0,160);int i=text.lastIndexOf(' ');if(i>=0)text=text.substring(0,i);}
  return text.length()>=1&&text.length()<=160?text:null;
 }
 static void need(boolean b)throws Exception{if(!b)throw new java.io.IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=CAP);JsonFormat052.validate(raw);JSONObject d=new JSONObject(raw);need(d.length()<=20);
  for(Iterator<String> it=d.keys();it.hasNext();){String k=it.next();JSONArray r=d.getJSONArray(k);need(r.length()==7&&r.get(0) instanceof String&&r.get(1) instanceof String&&validName(r.getString(0))&&k.equals(NaturalChat.fold(r.getString(0)))&&safeUrl(r.getString(1))&&validStamp(r.get(2))&&validStamp(r.get(3))&&r.getLong(3)>=r.getLong(2)&&r.get(4) instanceof Integer&&Arrays.asList(1,7,30).contains(r.getInt(4)));
   JSONArray hashes=r.getJSONArray(5);need(hashes.length()>=1&&hashes.length()<=3);Set<String> seen=new HashSet<>();
   for(int i=0;i<hashes.length();i++)need(hashes.get(i) instanceof String&&ExampleMemory059.SHA.matcher(hashes.getString(i)).matches()&&seen.add(hashes.getString(i)));
   if(!r.isNull(6))need(r.get(6) instanceof String&&r.getString(6).equals(preview(r.getString(6))));
  }return d;
 }
 static JSONArray sourceRecord(Command c,JSONObject anchor,long now)throws Exception{
  need(validName(c.name)&&Arrays.asList(1,7,30).contains(c.days));JSONObject source=ResearchRefresh054.target(anchor,c.index);need(source!=null&&safeUrl(source.optString("url"))&&validStamp(source.opt("read_at_epoch_ms")));
  long stamp=source.getLong("read_at_epoch_ms");need(stamp<=now);List<String> quotes=ResearchAudit059.quoted(source);need(!quotes.isEmpty());
  LinkedHashSet<String> hashes=new LinkedHashSet<>();for(String q:quotes)hashes.add(ExampleMemory059.digest(q));
  String excerpt=preview(quotes.get(0));
  return new JSONArray().put(c.name).put(source.getString("url")).put(stamp).put(stamp).put(c.days).put(new JSONArray(new ArrayList<>(hashes))).put(excerpt==null?JSONObject.NULL:excerpt);
 }
 static String status(JSONArray r,long now)throws Exception{long stamp=r.getLong(3);if(now<stamp)return "zegar urządzenia cofnięty; wymaga ponownego odczytu";return now>=stamp+r.getInt(4)*DAY?"termin sprawdzenia upłynął":"w zapisanym okresie, nie dowód aktualności strony";}
 static String time(long stamp)throws Exception{return CaptureTime053.label(new JSONObject().put("read_at_epoch_ms",stamp));}
 static String describe(JSONArray r,long now)throws Exception{
  String last=time(r.getLong(3)),prefix="Odczyt zapisany: ";if(last.startsWith(prefix))last=last.substring(prefix.length());
  return "Zapamiętane źródło: "+r.getString(0)+"\nAdres: "+r.getString(1)+"\n"+time(r.getLong(2))+"\nOstatnio potwierdzone fragmenty: "+last+"\nOkres ponownej kontroli: "+r.getInt(4)+" dni; "+status(r,now)+". Zachowano "+r.getJSONArray(5).length()+" odcisków cytatów."
   +(r.isNull(6)?"":"\nPoczątek zachowanego cytatu (historyczny, może być ucięty): „"+r.getString(6)+"…”")
   +"\nTo zapis historyczny. Aby sprawdzić ponownie, napisz „Odśwież zapamiętane źródło "+r.getString(0)+"”.";
 }
 static Set<String> freshHashes(PublicWeb.Page page,String url)throws Exception{
  need(page!=null&&page.url.equals(url)&&safeUrl(url));
  Set<String> out=new HashSet<>();int n=0;
  for(String raw:page.body){if(++n>128)break;String q=ResearchAudit059.literal(raw);if(q.length()>=30&&q.split(" ").length>=4&&!q.equals(page.title))out.add(ExampleMemory059.digest(q));}
  need(!out.isEmpty());return out;
 }
 interface Clock{long now();}
 static class Result{final String answer,updated;Result(String a,String u){answer=a;updated=u;}Result(String a){this(a,null);}}
 static Result apply(String raw,Command c,JSONObject anchor,PublicResearch.Reader reader,Clock clock)throws Exception{
  JSONObject d=load(raw);long now=clock.now();String mode=c.mode;
  if(mode.equals("list")){
   if(d.length()==0)return new Result("Nie mam zapamiętanych publicznych źródeł.");
   List<String> keys=new ArrayList<>();d.keys().forEachRemaining(keys::add);Collections.sort(keys);
   StringBuilder out=new StringBuilder("Zapamiętane publiczne źródła:");for(String k:keys){JSONArray r=d.getJSONArray(k);out.append("\n• ").append(r.getString(0)).append(" — ").append(status(r,now));}return new Result(out.toString());
  }
  if(mode.equals("bad")||!validName(c.name))return new Result(BAD);
  String k=NaturalChat.fold(c.name);JSONArray old=d.optJSONArray(k);String answer;
  if(mode.equals("save")||mode.equals("replace")){
   if(mode.equals("save")&&old!=null)return new Result("Taka nazwa źródła już istnieje. Użyj „Zastąp źródło S1 jako "+c.name+"”.");
   if(mode.equals("replace")&&old==null)return new Result(MISSING);
   if(old==null&&d.length()>=20)return new Result("Pamięć publicznych źródeł jest pełna (20). Usuń jedno źródło.");
   JSONArray row=sourceRecord(c,anchor,now);d.put(k,row);answer="Zapamiętałem publiczne źródło. Nie jest to potwierdzenie prawdziwości cytatu ani trening modelu.\n"+describe(row,now);
  }else if(old==null)return new Result(MISSING);
  else if(mode.equals("show"))return new Result(describe(old,now));
  else if(mode.equals("drop")){d.remove(k);answer="Usunąłem zapamiętane źródło. Historia rozmowy jest osobna.";}
  else if(mode.equals("refresh")){
   try{
    ResearchStop059.check();PublicWeb.Page page=reader.read(old.getString(1));ResearchStop059.check();
    Set<String> found=freshHashes(page,old.getString(1));JSONArray hashes=old.getJSONArray(5);int count=0;for(int i=0;i<hashes.length();i++)if(found.contains(hashes.getString(i)))count++;
    if(count!=hashes.length())return new Result("Ponowny odczyt tego samego adresu: odnaleziono "+count+"/"+hashes.length()+" zapisanych cytatów. Nie potwierdzam poprzedniego wniosku ani zmiany całej strony. Poprzedni zapis bez zmian.");
    now=clock.now();if(!validStamp(now)||now<old.getLong(3))return new Result(FAILED);
    old.put(3,now);d.put(k,old);answer="Ponownie odnalazłem "+count+"/"+hashes.length()+" dokładnych cytatów w publicznym odczycie. Zaktualizowałem czas sprawdzenia, nie potwierdzam prawdziwości twierdzeń ani całej strony.\n"+describe(old,now);
   }catch(ResearchStop059.Cancelled stop){throw stop;}catch(Exception e){ResearchStop059.check();return new Result(FAILED);}
  }else return new Result(BAD);
  String updated=d.toString();load(updated);return new Result(answer,updated);
 }
}
