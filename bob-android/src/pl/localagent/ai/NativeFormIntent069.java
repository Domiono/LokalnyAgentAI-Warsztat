package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Native form goal and schema preflight. Keeps real human labels, no model authority. */
final class NativeFormIntent069{
 static final String KIND="native_form069",PLAN_KIND="native_form_plan069";
 static final Pattern MARKER=Pattern.compile("(?iu)\\b(?:z\\s+polami|pola|pole(?!\\s+(?:tekstowe|liczbowe|daty)\\b)|rubryki|rubrykami|pól)\\b\\s*[:=]?\\s*");
 static final Pattern PLATFORM_ORIG=Pattern.compile("(?iu)\\b(?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urządzenie z androidem)\\b");
 static final Pattern PLATFORM=Pattern.compile("\\b(?:(?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urzadzenie z androidem)|android)\\b");
 static final Pattern MAKE=Pattern.compile("^(?:zrob|zrobic|stworz|stworzyc|utworz|utworzyc|napisz|napisac|przygotuj|przygotowac|zbuduj|zbudowac|wygeneruj|wygenerowac) (?:mi |dla mnie )?");
 static final Pattern FORM_TARGET=Pattern.compile("^(?:(?:prosty |prosta |lokalny |lokalna |mobilny |mobilna )?)(?:formularz(?: danych)?|apk formularza|plik apk formularza|aplikacje|apke|program)\\b");
 static final Pattern FORM_NOUN=Pattern.compile("^(?:formularz(?: danych)?|apk formularza|plik apk formularza)$");
 static final Pattern PURPOSE=Pattern.compile("(?:do (?:zapisywania|zapisu|wpisywania|wprowadzania|rejestrowania|prowadzenia|ewidencji|zbierania|notowania|gromadzenia|uzupelniania) (?:[a-z0-9-]+(?: [a-z0-9-]+){0,5})|(?:na|dla) (?:[a-z0-9-]+(?: [a-z0-9-]+){0,4})|(?:[a-z0-9-]+(?: [a-z0-9-]+){0,4}))");
 static final Pattern DATA_PURPOSE=Pattern.compile("^do (?:zapisywania|zapisu|wpisywania|wprowadzania|rejestrowania|prowadzenia|ewidencji|zbierania|notowania|gromadzenia|uzupelniania)\\b");
 static final Pattern SUPPORTED_HEAD_TAIL=Pattern.compile("(?: (?:lokalnie|offline|bez internetu|z zapisem lokalnym|z lokalnym zapisem|z eksportem csv|z zapisem do csv))$");
 static final Pattern SUPPORTED_FIELDS_TAIL=Pattern.compile("(?iu)(?:[,;]?\\s+(?:i|oraz)\\s+)(?:eksport(?:em)? (?:do )?csv|zapis(?:em)? (?:do )?csv|pobieranie csv|zapis lokalny|lokalny zapis|bez internetu|offline)\\s*$");
 static final Pattern EXTRA=Pattern.compile("\\b(?:wyslij\\w*|przeslij\\w*|udostepnij\\w*|opublikuj\\w*|wrzuc\\w*|github\\w*|nadpisz\\w*|usun\\w*|skasuj\\w*|zainstal\\w*|wgraj\\w*|wykonaj\\w*|uruchom\\w*|pobierz\\w*|synchroniz\\w*|zapisz\\w*|zbuduj\\w*|skompiluj\\w*|otworz\\w*|wczytaj\\w*|potem|nastepnie|haslo\\w*|password\\w*|token\\w*|secret\\w*|pesel|credential\\w*)\\b");
 static final Pattern LABEL_RE=Pattern.compile("[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,35}");
 static final Pattern TYPE_SUFFIX=Pattern.compile("(?iu)^(.+?)\\s*(?:\\((tekst|liczba|data)\\)|:\\s*(tekst|liczba|data)|\\s+(?:jako |typ )?(tekst|liczba|data))$");
 static final Pattern TYPE_PREFIX=Pattern.compile("(?iu)^(?:pole\\s+(tekstowe|liczbowe|daty)\\s+|(tekst|liczba|data)\\s*:\\s*)(.+)$");
 static final Pattern SPOKEN=Pattern.compile("\\b(?:napisz\\w*|opowiedz\\w*|powiedz\\w*|sprawdz\\w*|zrob\\w*|stworz\\w*|co|jak|czy|dlaczego|prosze|dziekuje|hej|ok|tak|nie|teraz|witam|czesc|chce|mozesz|potrafisz)\\b");
 static final Pattern NUMERIC=Pattern.compile("(?:kwota|cena|koszt|stawka|wartosc|suma|przychod|dochod|wydatek|ilosc|liczba|waga|wysokosc|szerokosc|dlugosc)(?: [a-z0-9-]+){0,3}");
 static final Pattern DATE=Pattern.compile("(?:data|termin)(?: [a-z0-9-]+){0,3}");
 static final String FIELDS_ASK="Jakie pola ma mieć ten formularz? Napisz np. „Nazwa, Kwota (liczba), Data (data), Uwagi”. Zwykłe pola potraktuję jako tekst; oczywiste kwoty/liczby i daty rozpoznam, a typ możesz podać jawnie. Dane będą zapisywane lokalnie, z eksportem CSV. Nie tworzę jeszcze źródeł.";
 static final String FIELDS_HOLD="Nie potwierdziłem jednoznacznego, bezpiecznego zestawu pól. Podaj od 1 do 8 różnych nazw pól i opcjonalnie typ: tekst, liczba albo data. Nie tworzę programu z dodatkowych poleceń, prywatnych danych ani nieznanych typów.";
 static final String READY_INFO="Mogę przygotować ten lokalny formularz z dokładnie tymi polami. Nie uruchomiłem tworzenia źródeł ani kompilacji.";
 static final String PENDING_BUILD="Najpierw podaj pola formularza. Do tej pory nie potwierdziłem źródeł ani APK.";
 static final String FORM_INFO="Mogę przygotować lokalny formularz Android z Twoimi polami, zapisem wpisów w urządzeniu i eksportem CSV. APK wymaga osobnej lokalnej kompilacji; instalacja to osobne działanie.";

 static final Pattern BAD_FIELD=Pattern.compile("[/\\\\=@\\[\\]{}<>]|\\b\\d{3,}\\b");
 static final Pattern COMPOSITE=Pattern.compile("(?iu)\\bimi[eę]\\s+i\\s+nazwisko\\b");
 static final Pattern SPLIT=Pattern.compile("(?iu)\\s*[,;]\\s*|\\s+(?:i|oraz)\\s+");
 static final Pattern APK_FORM=Pattern.compile("^(?:plik )?apk formularza\\b");
 static final Pattern OTHER_APP=Pattern.compile("\\b(?:docx|html|pdf|logowa\\w*|login\\w*)\\b");
 static final Pattern FORM_WORD=Pattern.compile("\\bformularz\\w*\\b");
 static final Pattern FIELD_LIST=Pattern.compile("[,;]|\\b(?:i|oraz)\\b");
 static final Pattern UNSUPPORTED_PURPOSE=Pattern.compile("^(?:z|bez)\\b|^do [a-z]+(?:ania|enia|owania|ywania)\\b"),CONJ=Pattern.compile("\\b(?:i|oraz)\\b"),HTML=Pattern.compile("\\bhtml\\b");
 static boolean match(Pattern p,String s){return p.matcher(s).matches();}
 static boolean find(Pattern p,String s){return p.matcher(s).find();}
 static String stripped(String s){return s.trim().replaceAll("[ .!?]+$","");}
 static String fold(String s){return NaturalChat.fold(s).replaceAll("[\\p{Z}\\s]+"," ").trim();}
 static boolean active(JSONObject a){
  return a!=null&&a.length()==4&&KIND.equals(a.optString("kind"))&&Arrays.asList("source_ready","apk_ready").contains(a.optString("build_state"))&&a.optString("source_sha").matches("[a-f0-9]{64}")&&a.optString("archive_sha").matches("[a-f0-9]{64}");
 }
 static JSONObject plan(String mode,JSONArray fields)throws Exception{
  if(!Arrays.asList("create","create_build").contains(mode))throw new IllegalArgumentException(FIELDS_HOLD);
  return new JSONObject().put("kind",PLAN_KIND).put("mode",mode).put("fields",fields==null?JSONObject.NULL:fields);
 }
 static boolean sameFields(JSONArray a,JSONArray b)throws Exception{
  if(a==null||b==null||a.length()!=b.length())return false;
  for(int i=0;i<a.length();i++){JSONObject x=a.getJSONObject(i),y=b.getJSONObject(i);if(x.length()!=2||!x.getString("label").equals(y.getString("label"))||!x.getString("type").equals(y.getString("type")))return false;}return true;
 }
 static String body(JSONArray fields)throws Exception{
  if(fields==null||fields.length()<1||fields.length()>8)throw new IllegalArgumentException(FIELDS_HOLD);
  List<String> list=new ArrayList<>();for(int i=0;i<fields.length();i++){JSONObject f=fields.getJSONObject(i);if(f.length()!=2||!(f.opt("label") instanceof String)||!(f.opt("type") instanceof String)||!Arrays.asList("tekst","liczba","data").contains(f.getString("type")))throw new IllegalArgumentException(FIELDS_HOLD);list.add(f.getString("label")+" ("+f.getString("type")+")");}
  return String.join(", ",list);
 }
 static boolean validPlan(JSONObject a){
  if(a==null||a.length()!=3||!PLAN_KIND.equals(a.optString("kind"))||!Arrays.asList("create","create_build").contains(a.optString("mode"))||!a.has("fields"))return false;
  if(a.isNull("fields"))return true;
  try{return sameFields(fieldsParse(body(a.getJSONArray("fields"))),a.getJSONArray("fields"));}catch(Exception e){return false;}
 }
 static JSONArray fieldsParse(String raw)throws Exception{
  if(raw==null||raw.trim().isEmpty()||raw.length()>300||raw.chars().anyMatch(c->c<32))throw new IllegalArgumentException(FIELDS_HOLD);
  String clean=raw.trim();while(true){String trimmed=SUPPORTED_FIELDS_TAIL.matcher(clean).replaceFirst("");if(trimmed.equals(clean))break;clean=trimmed.trim();}
  if(AppIntent069.secret(clean)||find(EXTRA,fold(clean))||find(BAD_FIELD,clean))throw new IllegalArgumentException(FIELDS_HOLD);
  Matcher names=COMPOSITE.matcher(clean);StringBuffer out=new StringBuffer();while(names.find())names.appendReplacement(out,Matcher.quoteReplacement(names.group().replace(' ','\u0001')));names.appendTail(out);
  String[] parts=SPLIT.split(out.toString(),-1);JSONArray fields=new JSONArray();Set<String> seen=new HashSet<>();
  for(String part:parts){
   String label=part.replace('\u0001',' ').trim().replaceAll("[\\p{Z}\\s]+"," ");String type;
   Matcher suffix=TYPE_SUFFIX.matcher(label),prefix=TYPE_PREFIX.matcher(label);
   if(suffix.matches()){label=suffix.group(1).trim();type=null;for(int i=2;i<=4;i++)if(suffix.group(i)!=null){type=suffix.group(i).toLowerCase(Locale.ROOT);break;}}
   else if(prefix.matches()){
    label=prefix.group(3).trim();String word=fold(prefix.group(1)!=null?prefix.group(1):prefix.group(2));
    type="tekstowe".equals(word)?"tekst":"liczbowe".equals(word)?"liczba":"daty".equals(word)?"data":word;
   }else{String key=fold(label);type=match(DATE,key)?"data":match(NUMERIC,key)?"liczba":"tekst";}
   String key=fold(label);if(!match(LABEL_RE,label)||!seen.add(key)||find(EXTRA,key)||find(SPOKEN,key)||Arrays.asList("tekst","liczba","csv","apk","android","tak","ok","nie","dziekuje").contains(key))throw new IllegalArgumentException(FIELDS_HOLD);
   fields.put(new JSONObject().put("label",label).put("type",type));
  }
  if(fields.length()<1||fields.length()>8||!sameFields(NativeForm069.parse(body(fields)),fields))throw new IllegalArgumentException(FIELDS_HOLD);return fields;
 }
 static final class Action{
  final String kind,mode;final JSONArray fields;
  Action(String k,String m,JSONArray f){kind=k;mode=m;fields=f;}
 }
 static final class Head{final String mode;final boolean info;Head(String m,boolean i){mode=m;info=i;}}
 static String lead(String t){return AppIntent069.LEAD.matcher(t).replaceFirst("");}
 static Head headForm(String head,boolean platformTail){
  String t=lead(stripped(fold(head)));Matcher modal=AppIntent069.MODAL.matcher(t);boolean isModal=modal.lookingAt();String b=isModal?t.substring(modal.end()):t;
  boolean personal=AppIntent069.PERSON.matcher(b).lookingAt();b=AppIntent069.PERSON.matcher(b).replaceFirst("");personal=personal||AppIntent069.PERSON_AFTER.matcher(b).lookingAt();
  Matcher verb=MAKE.matcher(b);if(!verb.lookingAt())return null;String rest=b.substring(verb.end());
  if(!(platformTail||find(PLATFORM,rest)||APK_FORM.matcher(rest).lookingAt()))return null;
  rest=PLATFORM.matcher(rest).replaceFirst("").trim().replaceAll(" +"," ");
  while(true){String tmp=SUPPORTED_HEAD_TAIL.matcher(rest).replaceFirst("");if(tmp.equals(rest))break;rest=tmp.trim();}
  Matcher m=FORM_TARGET.matcher(rest);if(!m.lookingAt())return null;
  String target=m.group().replaceFirst("^(?:prosty|prosta|lokalny|lokalna|mobilny|mobilna) ",""),purpose=rest.substring(m.end()).trim();
  if(!match(FORM_NOUN,target)&&!DATA_PURPOSE.matcher(purpose).lookingAt())return null;
  if(!purpose.isEmpty()&&!match(PURPOSE,purpose)||find(EXTRA,rest)||find(OTHER_APP,rest))return null;
  if(!purpose.isEmpty()&&!DATA_PURPOSE.matcher(purpose).lookingAt()&&(UNSUPPORTED_PURPOSE.matcher(purpose).lookingAt()||find(CONJ,purpose)))return null;
  return new Head(target.contains("apk formularza")?"create_build":"create",isModal&&!personal);
 }
 static Action newGoal(String text){
  if(text==null||text.trim().isEmpty()||text.length()>500)return null;
  String clean=stripped(text),head=clean,raw=null;Matcher marker=MARKER.matcher(clean);
  if(marker.find()){head=clean.substring(0,marker.start()).trim().replaceAll("[,:; ]+$","");raw=clean.substring(marker.end()).trim();}
  else if(clean.contains(":")){int i=clean.indexOf(':');head=clean.substring(0,i).trim();raw=clean.substring(i+1).trim();}
  boolean tail=false;if(raw!=null){Matcher p=PLATFORM_ORIG.matcher(raw);if(p.find()&&raw.substring(p.end()).replaceAll("[ .!?]+","").isEmpty()){tail=true;raw=raw.substring(0,p.start()).replaceAll("[ ,;]+$","");}}
  Head parsed=headForm(head,tail);
  if(parsed==null){
   String left=lead(fold(head));Matcher modal=AppIntent069.MODAL.matcher(left);if(modal.lookingAt())left=left.substring(modal.end());left=AppIntent069.PERSON.matcher(left).replaceFirst("");
   Matcher verb=MAKE.matcher(left);
   if(verb.lookingAt()&&(tail||find(PLATFORM,left))&&!find(HTML,left)){
    String rem=PLATFORM.matcher(left.substring(verb.end())).replaceFirst("").trim().replaceAll(" +"," ");
    Matcher target=FORM_TARGET.matcher(rem);if(target.lookingAt()&&target.group().contains("formularz"))return new Action("hold","create",null);
   }
   return null;
  }
  if(AppIntent069.secret(text))return new Action("hold",parsed.mode,null);
  if(raw==null||raw.isEmpty())return new Action("ask",parsed.mode,null);
  try{return new Action(parsed.info?"info":parsed.mode,parsed.mode,fieldsParse(raw));}catch(Exception invalid){return new Action("hold",parsed.mode,null);}
 }
 static JSONObject shadow()throws Exception{return new JSONObject().put("kind",AppIntent069.KIND).put("source_sha","aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa").put("archive_sha","bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb").put("build_state","source_ready");}
 static Action request(String text,JSONObject prior)throws Exception{
  Action fresh=newGoal(text);if(fresh!=null)return fresh;
  if(text==null||text.trim().isEmpty()||text.length()>500)return null;
  if(active(prior)){
   String control=AppIntent069.classify(text,shadow());
   if("hold".equals(control)){String b=lead(fold(text));Matcher modal=AppIntent069.MODAL.matcher(b);if(modal.lookingAt())b=b.substring(modal.end());b=AppIntent069.PERSON.matcher(b).replaceFirst("");if(AppIntent069.APP_HEAD.matcher(b).lookingAt())return null;}
   if(Arrays.asList("build","build_info","status","test","install_info","hold").contains(control))return new Action(control,"create",null);
  }
  if(validPlan(prior)){
   String control=AppIntent069.classify(text,shadow()),mode=prior.getString("mode");JSONArray fields=prior.optJSONArray("fields");
   if(Arrays.asList("build","build_info","status","test","install_info").contains(control)){
    if(fields==null)return new Action("ask",mode,null);
    if("build".equals(control))return new Action("create_build","create_build",fields);
    if("status".equals(control))return new Action("create","create",fields);
    return new Action("info",mode,fields);
   }
   String clean=stripped(text);Matcher marker=MARKER.matcher(clean);boolean m=marker.lookingAt();String raw=m?clean.substring(marker.end()):clean;
   if(!m&&find(SPOKEN,fold(raw)))return null;
   if(m||find(FIELD_LIST,fold(raw))||match(TYPE_SUFFIX,raw)||match(TYPE_PREFIX,raw)){
    try{return new Action(mode,mode,fieldsParse(raw));}catch(Exception invalid){return new Action("hold",mode,null);}
   }
  }
  return null;
 }
}
