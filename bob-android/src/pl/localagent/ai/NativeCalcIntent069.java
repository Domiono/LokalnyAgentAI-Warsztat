package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Scope an explicit Android calculator goal; no inferred formula or model action. */
final class NativeCalcIntent069{
 static final String KIND="native_calc069",PLAN_KIND="native_calc_plan069";
 static final String ASK="Jaki wzór ma obliczać ten kalkulator? Podaj go zwykłymi słowami, np. „cena razy dni” lub „(przychod minus koszt) przez dni”. Nazwy we wzorze będą polami liczbowymi. Nie przygotowałem jeszcze źródeł.";
 static final String HOLD="Nie potwierdziłem jednego bezpiecznego wzoru. Podaj tylko wzór z 1–6 nazwami pól, prostymi liczbami i działaniami +, -, *, / lub słowami plus, minus, razy, przez. Nie tworzę programu z dodatkowych poleceń ani prywatnych danych.";
 static final String INFO="Mogę przygotować lokalny kalkulator z tym wzorem. Nie uruchomiłem tworzenia źródeł ani kompilacji.";
 static final String PENDING="Nie powstały jeszcze potwierdzone źródła ani APK.";
 static final String MAKE="(?:zrob|zrobic|stworz|stworzyc|utworz|utworzyc|napisz|napisac|przygotuj|przygotowac|zbuduj|zbudowac|wygeneruj|wygenerowac)";
 static final Pattern HEAD=Pattern.compile("^"+MAKE+" (?:mi |dla mnie )?(?:prosty |lokalny |mobilny )?(?:kalkulator|apk kalkulatora|plik apk kalkulatora|aplikacje kalkulator|aplikacje|program|apke)(?= |$)");
 static final Pattern PLATFORM=Pattern.compile("\\b(?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urzadzenie z androidem|na telefon)\\b");
 static final Pattern MARKER=Pattern.compile("(?iu)\\s+(?:ze wzorem|z wzorem|według wzoru|wedlug wzoru|wzór|wzor|formuła|formula)\\s*[:=]?\\s*");
 static final Pattern CALC_PURPOSE=Pattern.compile("^do (?:liczenia|obliczania|wyliczania|przeliczania|obliczen)\\b");
 static final Pattern PURPOSE=Pattern.compile("(?:do (?:liczenia|obliczania|wyliczania|przeliczania|obliczen|obliczeń) [a-z0-9 -]{1,70}|[a-z0-9_-]+(?: [a-z0-9_-]+){0,4})");
 static final Pattern EXTRA=Pattern.compile("\\b(?:wyslij\\w*|przeslij\\w*|udostepnij\\w*|opublikuj\\w*|github\\w*|nadpisz\\w*|usun\\w*|skasuj\\w*|zainstal\\w*|wgraj\\w*|uruchom\\w*|wykonaj\\w*|pobierz\\w*|zapisz\\w*|wczytaj\\w*|otworz\\w*|zbuduj\\w*|skompiluj\\w*|potem|nastepnie|haslo\\w*|pesel\\w*|password\\w*|token\\w*|secret\\w*|credential\\w*|i|oraz)\\b");
 static final Pattern SPOKEN=Pattern.compile("\\b(?:co|jak|czy|dlaczego|hej|ok|tak|nie|teraz|prosze|dziekuje|czesc|chce|mozesz|potrafisz|napisz|powiedz|zrob|sprawdz|przygotuj|licz|oblicz)\\b");
 static final Pattern MATH=Pattern.compile("[+*/-]|\\b(?:plus|minus|razy|przez)\\b");
 static String normalized(String s){return NaturalChat.fold(s).replaceAll("[\\p{Z}\\s]+"," ").trim().replaceAll("[ .!?]+$","");}
 static boolean find(Pattern p,String s){return p.matcher(s).find();}
 static String formulaText(String s)throws Exception{
  if(s==null||s.length()>220||s.trim().isEmpty()||s.chars().anyMatch(c->c<32)||AppIntent069.secret(s))throw new IllegalArgumentException(HOLD);
  String t=normalized(s).replaceFirst("^(?:wzor|formula|wynik)\\s*(?:[:=]|to\\b)\\s*","");
  if(find(EXTRA,t)||find(SPOKEN,t)||t.contains(";"))throw new IllegalArgumentException(HOLD);
  JSONArray names=NativeCalc069.parse(t).getJSONArray("names");
  for(int i=0;i<names.length();i++)if(!names.getString(i).matches("[a-z][a-z0-9_]{0,23}"))throw new IllegalArgumentException(HOLD);return t;
 }
 static boolean active(JSONObject a){
  return a!=null&&a.length()==4&&KIND.equals(a.optString("kind"))&&Arrays.asList("source_ready","apk_ready").contains(a.optString("build_state"))&&a.optString("source_sha").matches("[a-f0-9]{64}")&&a.optString("archive_sha").matches("[a-f0-9]{64}");
 }
 static JSONObject plan(String mode,String formula)throws Exception{
  if(!Arrays.asList("create","create_build").contains(mode)||formula!=null&&!formulaText(formula).equals(formula))throw new IllegalArgumentException(HOLD);
  return new JSONObject().put("kind",PLAN_KIND).put("mode",mode).put("formula",formula==null?JSONObject.NULL:formula);
 }
 static boolean validPlan(JSONObject a){
  if(a==null||a.length()!=3||!PLAN_KIND.equals(a.optString("kind"))||!a.has("formula"))return false;
  try{plan(a.getString("mode"),a.isNull("formula")?null:a.getString("formula"));return true;}catch(Exception invalid){return false;}
 }
 static final class Action{final String kind,mode,formula;Action(String a,String m,String f){kind=a;mode=m;formula=f;}}
 static Action newGoal(String text){
  if(text==null||text.trim().isEmpty()||text.length()>500)return null;
  String clean=text.trim().replaceAll("[ .!?]+$",""),head=clean,raw=null;Matcher m=MARKER.matcher(clean);
  if(m.find()){head=clean.substring(0,m.start()).trim().replaceAll("[ ,;:]+$","");raw=clean.substring(m.end()).trim();}
  else if(clean.contains(":")){int i=clean.indexOf(":");head=clean.substring(0,i);raw=clean.substring(i+1).trim();}
  String t=AppIntent069.LEAD.matcher(normalized(head)).replaceFirst("");Matcher modal=AppIntent069.MODAL.matcher(t);boolean isModal=modal.lookingAt();String b=isModal?t.substring(modal.end()):t;
  boolean personal=AppIntent069.PERSON.matcher(b).lookingAt();b=AppIntent069.PERSON.matcher(b).replaceFirst("");personal=personal||Pattern.compile("^"+MAKE+" (?:mi|dla mnie)\\b").matcher(b).find();
  Matcher p=PLATFORM.matcher(b);boolean platform=p.find();if(platform)b=(b.substring(0,p.start())+b.substring(p.end())).trim().replaceAll(" +"," ");
  Matcher h=HEAD.matcher(b);if(!h.lookingAt()||!platform&&!h.group().contains("apk kalkulatora"))return null;
  String mode=h.group().contains("apk kalkulatora")?"create_build":"create",rest=b.substring(h.end()).trim();
  if(!h.group().contains("kalkulator")&&!CALC_PURPOSE.matcher(rest).lookingAt())return null;
  rest=Arrays.asList("lokalnie","offline","bez internetu").contains(rest)?"":rest.replaceFirst(" (?:lokalnie|offline|bez internetu)$","").trim();
  if(b.contains("html"))return null;
  if(AppIntent069.secret(text)||find(EXTRA,rest)||!rest.isEmpty()&&!PURPOSE.matcher(rest).matches())return new Action("hold",mode,null);
  if(raw==null||raw.isEmpty())return new Action("ask",mode,null);
  try{return new Action(isModal&&!personal?"info":mode,mode,formulaText(raw));}catch(Exception invalid){return new Action("hold",mode,null);}
 }
 static JSONObject shadow()throws Exception{return new JSONObject().put("kind",AppIntent069.KIND).put("source_sha","aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa").put("archive_sha","bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb").put("build_state","source_ready");}
 static Action request(String text,JSONObject prior)throws Exception{
  Action fresh=newGoal(text);if(fresh!=null)return fresh;
  if(text==null||text.trim().isEmpty()||text.length()>500)return null;
  if(active(prior)){
   String control=AppIntent069.classify(text,shadow());
   if("hold".equals(control)&&AppIntent069.APP_HEAD.matcher(AppIntent069.LEAD.matcher(normalized(text)).replaceFirst("")).lookingAt())return null;
   if(Arrays.asList("build","build_info","status","test","install_info","hold").contains(control))return new Action(control,"create",null);
  }
  if(validPlan(prior)){
   String control=AppIntent069.classify(text,shadow()),mode=prior.getString("mode"),f=prior.isNull("formula")?null:prior.getString("formula");
   if(Arrays.asList("build","build_info","status","test","install_info").contains(control)){
    if(f==null)return new Action("ask",mode,null);
    if("build".equals(control))return new Action("create_build","create_build",f);
    if("status".equals(control))return new Action("create","create",f);
    return new Action("info",mode,f);
   }
   String t=normalized(text);boolean explicit=Pattern.compile("^(?:wzor|formula|wynik)\\s*(?:[:=]|to\\b)").matcher(t).find();
   if(explicit||find(MATH,t)&&!find(SPOKEN,t)){try{return new Action(mode,mode,formulaText(text));}catch(Exception invalid){return new Action("hold",mode,null);}}
  }
  return null;
 }
}
