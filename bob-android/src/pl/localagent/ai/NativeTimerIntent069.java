package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Native timer/stopwatch application goal, not a scheduled alarm. */
final class NativeTimerIntent069{
 static final String KIND="native_timer069",PLAN_KIND="native_timer_plan069";
 static final String ASK="Jakie czasy ma mieć minutnik? Podaj od 1 do 8 nazw i czasów, np. „Praca: 25 minut, Przerwa: 5 minut”, albo napisz „sam stoper”. Obsługuje od 1 sekundy do 24 godzin. Nie przygotowałem jeszcze źródeł.";
 static final String HOLD="Nie potwierdziłem bezpiecznego zestawu czasów. Podaj od 1 do 8 różnych nazw i czasy od 1 sekundy do 24 godzin, bez dodatkowych poleceń, albo „sam stoper”. Nie tworzę programu z prywatnych danych.";
 static final String INFO="Mogę przygotować ten lokalny minutnik i stoper. Nie uruchomiłem tworzenia źródeł ani kompilacji.";
 static final String PENDING="Nie powstały jeszcze potwierdzone źródła ani APK.";
 static final String MAKE="(?:zrob|zrobic|stworz|stworzyc|utworz|utworzyc|napisz|napisac|przygotuj|przygotowac|zbuduj|zbudowac|wygeneruj|wygenerowac)";
 static final Pattern HEAD=Pattern.compile("^"+MAKE+" (?:mi |dla mnie )?(?:prosty |lokalny |mobilny )?(?:apk (?:minutnika(?: i stopera)?|stopera(?: i minutnika)?)|plik apk (?:minutnika(?: i stopera)?|stopera(?: i minutnika)?)|minutnik(?: i stoper)?|stoper(?: i minutnik)?|timer|aplikacje|program|apke)(?= |$)");
 static final Pattern PLATFORM=Pattern.compile("\\b(?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urzadzenie z androidem|na telefon)\\b");
 static final Pattern MARKER=Pattern.compile("(?iu)\\s+(?:z czasami|z presetami|z ustawieniami|z odliczaniem|czasy|presety|ustawienia|odliczanie)\\s*[:=]?\\s*");
 static final Pattern PURPOSE=Pattern.compile("(?:do (?:odmierzania|odliczania|mierzenia|pomiaru) czasu|do (?:odliczania|odmierzania) [a-z0-9 -]{1,60}|[a-z0-9_-]+(?: [a-z0-9_-]+){0,4})");
 static final Pattern TIME_PURPOSE=Pattern.compile("^do (?:odmierzania|odliczania|mierzenia|pomiaru) czasu\\b");
 static final Pattern EXTRA=Pattern.compile("\\b(?:wyslij\\w*|przeslij\\w*|udostepnij\\w*|opublikuj\\w*|github\\w*|nadpisz\\w*|usun\\w*|skasuj\\w*|zainstal\\w*|wgraj\\w*|uruchom\\w*|wykonaj\\w*|pobierz\\w*|zapisz\\w*|wczytaj\\w*|otworz\\w*|zbuduj\\w*|skompiluj\\w*|potem|nastepnie|haslo\\w*|pesel\\w*|password\\w*|token\\w*|secret\\w*|credential\\w*|alarm\\w*|powiadom\\w*|tle)\\b");
 static final Pattern SPOKEN=Pattern.compile("\\b(?:co|jak|czy|dlaczego|hej|ok|tak|nie|teraz|prosze|dziekuje|czesc|chce|mozesz|potrafisz|napisz|powiedz|zrob|sprawdz|przygotuj|ustaw|odlicz)\\b");
 static final Pattern UNIT=Pattern.compile("(\\d{1,5})\\s*(godzina|godzine|godziny|godzin|godz\\.?|h|minuta|minute|minuty|minut|min\\.?|m|sekunda|sekunde|sekundy|sekund|sek\\.?|s)(?=\\s|\\d|$)");
 static final Pattern LABEL=Pattern.compile("[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,47}");
 static final Pattern SPLIT=Pattern.compile("(?iu)\\s*[,;]\\s*|\\s+(?:i|oraz)\\s+");
 static String folded(String s){return NaturalChat.fold(s).replaceAll("[\\p{Z}\\s]+"," ").trim();}
 static String normalized(String s){return folded(s).replaceAll("[ .!?]+$","");}
 static boolean find(Pattern p,String s){return p.matcher(s).find();}
 static void need(boolean b){if(!b)throw new IllegalArgumentException(HOLD);}
 static int duration(String text){
  String t=folded(text);int i=0,total=0,last=86401,parts=0;
  while(i<t.length()){
   Matcher m=UNIT.matcher(t).region(i,t.length());need(m.lookingAt());
   int n=Integer.parseInt(m.group(1));String u=m.group(2);int mult=u.startsWith("godz")||u.equals("h")?3600:u.startsWith("min")||u.equals("m")?60:1;
   need(n>0&&mult<last&&(parts==0||n<60));total+=n*mult;last=mult;parts++;i=m.end();while(i<t.length()&&Character.isWhitespace(t.charAt(i)))i++;
  }
  need(total>=1&&total<=86400);return total;
 }
 static JSONArray parsePresets(String raw)throws Exception{
  need(raw!=null&&!raw.trim().isEmpty()&&raw.length()<=420&&!raw.chars().anyMatch(c->c<32)&&!AppIntent069.secret(raw));
  if(Arrays.asList("sam stoper","tylko stoper","bez minutnika").contains(normalized(raw)))return new JSONArray();
  need(!find(EXTRA,normalized(raw)));
  String clean=raw.trim().replaceAll("[ .!?]+$","").replaceFirst("(?iu)^\\s*(?:czasy|presety|ustawienia)\\s*[:=]\\s*","");
  clean=clean.replaceAll("(?iu)(\\d\\s*(?:godzin(?:a|ę|y)?|godz\\.?|h|minut(?:a|ę|y)?|min\\.?|m|sekund(?:a|ę|y)?|sek\\.?|s))\\s+(?:i|oraz)\\s+(?=\\d)","$1 ");
  JSONArray out=new JSONArray();Set<String> seen=new HashSet<>();
  for(String item:SPLIT.split(clean,-1)){
   String label=null;int seconds=0;Matcher m=Pattern.compile("(?<![A-Za-z0-9_])\\d").matcher(item);
   while(m.find()){
    String tail=item.substring(m.start()).trim();if(!UNIT.matcher(folded(tail)).lookingAt())continue;
    seconds=duration(tail);label=item.substring(0,m.start()).replaceAll("^[ :=]+|[ :=]+$","");if(label.isEmpty())label=tail;break;
   }
   need(label!=null);label=label.trim().replaceAll("[\\p{Z}\\s]+"," ");String key=normalized(label);
   need(LABEL.matcher(label).matches()&&seen.add(key)&&!find(SPOKEN,key)&&!find(EXTRA,key));
   out.put(new JSONObject().put("label",label).put("seconds",seconds));
  }
  need(out.length()>=1&&out.length()<=8);return checked(out);
 }
 static JSONArray checked(JSONArray p)throws Exception{
  need(p!=null&&p.length()<=8);Set<String> seen=new HashSet<>();
  for(int i=0;i<p.length();i++){
   JSONObject r=p.getJSONObject(i);need(r.length()==2&&r.opt("label") instanceof String&&r.opt("seconds") instanceof Integer);
   String label=r.getString("label"),key=normalized(label);int n=r.getInt("seconds");
   need(LABEL.matcher(label).matches()&&n>=1&&n<=86400&&seen.add(key)&&!find(EXTRA,key)&&!find(SPOKEN,key)&&!AppIntent069.secret(label));
  }
  return NativeTimer069.checked(p);
 }
 static boolean active(JSONObject a){
  return a!=null&&a.length()==4&&KIND.equals(a.optString("kind"))&&Arrays.asList("source_ready","apk_ready").contains(a.optString("build_state"))&&a.optString("source_sha").matches("[a-f0-9]{64}")&&a.optString("archive_sha").matches("[a-f0-9]{64}");
 }
 static JSONObject plan(String mode,JSONArray presets)throws Exception{
  need(Arrays.asList("create","create_build").contains(mode));if(presets!=null)checked(presets);
  return new JSONObject().put("kind",PLAN_KIND).put("mode",mode).put("presets",presets==null?JSONObject.NULL:presets);
 }
 static boolean validPlan(JSONObject a){
  if(a==null||a.length()!=3||!PLAN_KIND.equals(a.optString("kind"))||!a.has("presets"))return false;
  try{plan(a.getString("mode"),a.isNull("presets")?null:a.getJSONArray("presets"));return true;}catch(Exception invalid){return false;}
 }
 static final class Action{final String kind,mode;final JSONArray presets;Action(String a,String m,JSONArray p){kind=a;mode=m;presets=p;}}
 static Action newGoal(String text){
  if(text==null||text.trim().isEmpty()||text.length()>550)return null;
  String clean=text.trim().replaceAll("[ .!?]+$",""),head=clean,raw=null;Matcher m=MARKER.matcher(clean);
  if(m.find()){head=clean.substring(0,m.start()).trim().replaceAll("[ ,;:]+$","");raw=clean.substring(m.end()).trim();}
  else if(clean.contains(":")){int i=clean.indexOf(":");head=clean.substring(0,i);raw=clean.substring(i+1).trim();}
  String t=AppIntent069.LEAD.matcher(normalized(head)).replaceFirst("");Matcher modal=AppIntent069.MODAL.matcher(t);boolean isModal=modal.lookingAt();String b=isModal?t.substring(modal.end()):t;
  boolean personal=AppIntent069.PERSON.matcher(b).lookingAt();b=AppIntent069.PERSON.matcher(b).replaceFirst("");personal=personal||Pattern.compile("^"+MAKE+" (?:mi|dla mnie)\\b").matcher(b).find();
  Matcher p=PLATFORM.matcher(b);boolean platform=p.find();if(platform)b=(b.substring(0,p.start())+b.substring(p.end())).trim().replaceAll(" +"," ");
  Matcher h=HEAD.matcher(b);if(!h.lookingAt()||!platform&&!h.group().contains("apk "))return null;
  String target=h.group(),mode=target.contains("apk ")?"create_build":"create",rest=b.substring(h.end()).trim();
  if(!target.contains("minutnik")&&!target.contains("stoper")&&!target.contains("timer")&&!TIME_PURPOSE.matcher(rest).lookingAt())return null;
  rest=Arrays.asList("lokalnie","offline","bez internetu").contains(rest)?"":rest.replaceFirst(" (?:lokalnie|offline|bez internetu)$","").trim();
  if(b.contains("html"))return null;
  rest=rest.replaceFirst("(?:^| )(?:bez alarmu(?: w tle)?|bez powiadomien)$","").trim();
  if(AppIntent069.secret(text)||find(EXTRA,rest))return new Action("hold",mode,null);
  if(raw==null&&rest.startsWith("na ")){try{duration(rest.substring(3));raw=rest.substring(3);rest="";}catch(Exception invalid){return new Action("hold",mode,null);}}
  if(!rest.isEmpty()&&!PURPOSE.matcher(rest).matches()||Pattern.compile("\\b(?:i|oraz|lub|albo)\\b").matcher(rest).find())return new Action("hold",mode,null);
  boolean stopwatch=target.contains("stoper")&&!target.contains("minutnik");
  if(raw==null||raw.isEmpty())return stopwatch?new Action(isModal&&!personal?"info":mode,mode,new JSONArray()):new Action("ask",mode,null);
  try{return new Action(isModal&&!personal?"info":mode,mode,parsePresets(raw));}catch(Exception invalid){return new Action("hold",mode,null);}
 }
 static JSONObject shadow()throws Exception{return new JSONObject().put("kind",AppIntent069.KIND).put("source_sha","aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa").put("archive_sha","bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb").put("build_state","source_ready");}
 static Action request(String text,JSONObject prior)throws Exception{
  Action fresh=newGoal(text);if(fresh!=null)return fresh;
  if(text==null||text.trim().isEmpty()||text.length()>550)return null;
  if(active(prior)){
   String control=AppIntent069.classify(text,shadow());
   if("hold".equals(control)){
    String body=AppIntent069.LEAD.matcher(normalized(text)).replaceFirst("");Matcher modal=AppIntent069.MODAL.matcher(body);if(modal.lookingAt())body=body.substring(modal.end());body=AppIntent069.PERSON.matcher(body).replaceFirst("");
    if(AppIntent069.APP_HEAD.matcher(body).lookingAt())return null;
   }
   if(Arrays.asList("build","build_info","status","test","install_info","hold").contains(control))return new Action(control,"create",null);
  }
  if(validPlan(prior)){
   String control=AppIntent069.classify(text,shadow()),mode=prior.getString("mode");JSONArray p=prior.isNull("presets")?null:prior.getJSONArray("presets");
   if(Arrays.asList("build","build_info","status","test","install_info").contains(control)){
    if(p==null)return new Action("ask",mode,null);
    if("build".equals(control))return new Action("create_build","create_build",p);
    if("status".equals(control))return new Action("create","create",p);
    return new Action("info",mode,p);
   }
   String t=normalized(text);boolean explicit=Pattern.compile("^(?:czasy|presety|ustawienia)\\s*[:=]").matcher(t).find();
   if(Arrays.asList("sam stoper","tylko stoper","bez minutnika").contains(t)||explicit||Pattern.compile("\\d").matcher(t).find()&&!find(SPOKEN,t)){
    try{return new Action(mode,mode,parsePresets(text));}catch(Exception invalid){return new Action("hold",mode,null);}
   }
  }
  return null;
 }
 static String display(JSONArray p)throws Exception{checked(p);if(p.length()==0)return "sam stoper (bez presetów minutnika)";List<String> names=new ArrayList<>();for(int i=0;i<p.length();i++){JSONObject r=p.getJSONObject(i);names.add(r.getString("label")+" ("+r.getInt("seconds")+" s)");}return String.join(", ",names);}
}
