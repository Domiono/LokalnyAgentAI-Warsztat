package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact natural composed form schema, with one validated expression. */
final class NativeComposeIntent069{
 static final String KIND="native_composed_form069",PLAN_KIND="native_compose_plan069";
 static final String ASK_FIELDS="Jakie pola ma mieć ten formularz z obliczeniami? Podaj do 7 nazw, np. „Nazwa, Stawka, Dni (liczba)”. Wynik obliczany jest osobnym polem. Nie przygotowałem jeszcze źródeł.";
 static final String ASK_FORMULA="Jak ma się nazywać wynik i jak go obliczać? Napisz np. „Kwota = stawka razy dni”. Mogę użyć tylko pól liczbowych z tego formularza. Nie przygotowałem jeszcze źródeł.";
 static final String HOLD="Nie potwierdziłem bezpiecznego formularza z obliczeniami. Podaj do 7 różnych nazw pól i jeden nazwany wynik z prostym wzorem, np. „Nazwa, Stawka, Dni; Kwota = stawka razy dni”. Nie tworzę programu z dodatkowych poleceń ani prywatnych danych.";
 static final String BIND="Nie potwierdziłem powiązania wzoru z istniejącymi polami liczbowymi. Podaj poprawny wzór albo popraw nazwy i typy pól; nie przygotowałem źródeł.";
 static final String INFO="Mogę połączyć ten formularz i wzór w lokalną aplikację Android. Nie uruchomiłem tworzenia źródeł ani kompilacji.";
 static final Pattern CUE=Pattern.compile("\\b(?:z obliczeniami|z (?:automatycznym )?obliczaniem(?: wyniku)?|z wyliczanym wynikiem|z obliczanym polem|z polem obliczanym)\\b");
 static final Pattern RESULT=Pattern.compile("(?iu)(?:^|[,;]\\s*|\\s+(?:i|oraz)\\s+)(obliczany wynik|obliczane pole|pole obliczane|wyliczany wynik|wynik obliczany|obliczaj|oblicz|wyliczaj|wylicz|wynik)\\b\\s*:?\\s*");
 static final Pattern EQUAL=Pattern.compile("(?iu)\\s*(?:=|:|\\bjako\\b|\\bwedług wzoru\\b|\\bwedlug wzoru\\b)\\s*");
 static final Pattern CALC_PURPOSE=Pattern.compile("\\bdo (?:obliczania|liczenia|wyliczania|przeliczania) [a-z0-9-]+(?: [a-z0-9-]+){0,5}$");
 static final Pattern EXPR=Pattern.compile("[a-z0-9_ .,()+*/-]+"),FORM_NOUN=Pattern.compile("\\b(?:formularz\\w*|aplikacj\\w*|apke|program)\\b");
 static String norm(String s){return NaturalChat.fold(s).replaceAll("[\\p{Z}\\s]+"," ").trim().replaceAll("[ .!?]+$","");}
 static boolean safe(String s){return s!=null&&!AppIntent069.secret(s)&&!s.chars().anyMatch(c->c<32);}
 static boolean find(Pattern p,String s){return p.matcher(s).find();}
 static void need(boolean b){if(!b)throw new IllegalArgumentException(HOLD);}
 static String cleanFields(String raw){
  String s=raw.trim().replaceAll("[ .!?]+$","");
  while(true){String t=NativeFormIntent069.SUPPORTED_FIELDS_TAIL.matcher(s).replaceFirst("");if(t.equals(s))return s;s=t.trim();}
 }
 static final class Fields{JSONArray fields,implicit;Fields(JSONArray f,JSONArray i){fields=f;implicit=i;}}
 static Fields fieldsWithImplicit(String raw)throws Exception{
  String clean=cleanFields(raw);Matcher marker=NativeFormIntent069.MARKER.matcher(clean);if(marker.lookingAt())clean=clean.substring(marker.end()).trim();
  JSONArray vals=NativeFormIntent069.fieldsParse(clean);need(vals.length()<=7);for(int i=0;i<vals.length();i++)need(!Pattern.compile("\\b(?:oblicz\\w*|wylicz\\w*)\\b").matcher(NaturalChat.fold(vals.getJSONObject(i).getString("label"))).find());
  Matcher names=NativeFormIntent069.COMPOSITE.matcher(clean);StringBuffer out=new StringBuffer();while(names.find())names.appendReplacement(out,Matcher.quoteReplacement(names.group().replace(' ','\u0001')));names.appendTail(out);
  String[] parts=NativeFormIntent069.SPLIT.split(out.toString(),-1);need(parts.length==vals.length());JSONArray implicit=new JSONArray();
  for(int i=0;i<parts.length;i++){
   String t=parts[i].replace('\u0001',' ').trim().replaceAll("[\\p{Z}\\s]+"," ");
   if(!NativeFormIntent069.TYPE_SUFFIX.matcher(t).matches()&&!NativeFormIntent069.TYPE_PREFIX.matcher(t).matches())implicit.put(vals.getJSONObject(i).getString("label"));
  }
  return new Fields(vals,implicit);
 }
 static String resultLabel(String s)throws Exception{
  need(s!=null);String label=s.trim().replaceAll("[\\p{Z}\\s]+"," ");need(NativeFormIntent069.LABEL_RE.matcher(label).matches());
  JSONArray f=NativeFormIntent069.fieldsParse(label+" (liczba)");need(f.length()==1&&f.getJSONObject(0).getString("label").equals(label)&&f.getJSONObject(0).getString("type").equals("liczba"));return label;
 }
 static String rawFormula(String s){
  need(safe(s)&&s.length()>=1&&s.length()<=220);String t=norm(s);
  need(EXPR.matcher(t).matches()&&!find(NativeCalcIntent069.EXTRA,t)&&!find(NativeCalcIntent069.SPOKEN,t)&&find(NativeCalcIntent069.MATH,t));return t;
 }
 static String[] expression(String s,String fallback)throws Exception{
  Matcher m=EQUAL.matcher(s);need(m.find());String label=s.substring(0,m.start()).trim();if(label.isEmpty())label=fallback;
  need(label!=null);return new String[]{resultLabel(label),rawFormula(s.substring(m.end()))};
 }
 static final class Details{String fields,result,formula;Details(String f,String r,String v){fields=f;result=r;formula=v;}}
 static boolean resultPrefix(String marker,String tail){
  Matcher m=EQUAL.matcher(tail);if(!m.find())return false;
  String label=tail.substring(0,m.start()).trim().replaceAll("[\\p{Z}\\s]+"," ");
  return NativeFormIntent069.LABEL_RE.matcher(label).matches()||label.isEmpty()&&NaturalChat.fold(marker).startsWith("wynik");
 }
 static Details splitDetails(String raw)throws Exception{
  String clean=cleanFields(raw);Matcher m=RESULT.matcher(clean);
  while(m.find()){
   String tail=clean.substring(m.end());
   if(resultPrefix(m.group(1),tail)){String[] x=expression(tail,NaturalChat.fold(m.group(1)).startsWith("wynik")?"Wynik":null);return new Details(clean.substring(0,m.start()).replaceAll("^[ ,;]+|[ ,;]+$",""),x[0],x[1]);}
  }
  if(clean.contains("=")){int cut=clean.lastIndexOf(';');String[] x=expression(cut>=0?clean.substring(cut+1):clean,null);return new Details(cut>=0?clean.substring(0,cut).replaceAll("^[ ,;]+|[ ,;]+$",""):"",x[0],x[1]);}
  return new Details(clean,null,null);
 }
 static void checkedFields(JSONArray fields,JSONArray implicit)throws Exception{
  if(fields==null){need(implicit!=null&&implicit.length()==0);return;}
  need(fields.length()>=1&&fields.length()<=7&&NativeFormIntent069.sameFields(NativeFormIntent069.fieldsParse(NativeFormIntent069.body(fields)),fields)&&implicit!=null);
  Set<String> all=new HashSet<>(),seen=new HashSet<>();for(int i=0;i<fields.length();i++)all.add(fields.getJSONObject(i).getString("label"));
  for(int i=0;i<implicit.length();i++){Object v=implicit.get(i);need(v instanceof String&&all.contains(v)&&seen.add((String)v));}
 }
 static JSONObject specFor(JSONArray fields,JSONArray implicit,String result,String formula)throws Exception{
  checkedFields(fields,implicit);need(fields!=null&&result!=null&&formula!=null);
  String raw=rawFormula(formula);Set<String> by=new HashSet<>(),implied=new HashSet<>();List<String> labels=new ArrayList<>();
  for(int i=0;i<implicit.length();i++)implied.add(implicit.getString(i));
  for(int i=0;i<fields.length();i++){
   String original=fields.getJSONObject(i).getString("label"),label=NaturalChat.fold(original),key=label.replace(" ","_");need(by.add(key));
   if(label.contains("-")&&Pattern.compile("(?<![a-z0-9_])"+Pattern.quote(label)+"(?![a-z0-9_])").matcher(raw).find())throw new IllegalArgumentException(BIND);
   if(original.contains(" "))labels.add(label);
  }
  labels.sort((a,b)->{int cmp=Integer.compare(b.length(),a.length());return cmp!=0?cmp:a.compareTo(b);});
  for(String label:labels)raw=raw.replaceAll("(?<![a-z0-9_])"+Pattern.quote(label)+"(?![a-z0-9_])",Matcher.quoteReplacement(label.replace(" ","_")));
  String mapped=NativeCalcIntent069.formulaText(raw);JSONArray names=NativeCalc069.parse(mapped).getJSONArray("names");Set<String> used=new HashSet<>();for(int i=0;i<names.length();i++)used.add(names.getString(i));
  JSONArray adjusted=new JSONArray();for(int i=0;i<fields.length();i++){
   JSONObject f=fields.getJSONObject(i);String label=f.getString("label"),kind=f.getString("type"),key=NaturalChat.fold(label).replace(" ","_");
   if("tekst".equals(kind)&&implied.contains(label)&&used.contains(key))kind="liczba";
   adjusted.put(new JSONObject().put("label",label).put("type",kind));
  }
  return NativeComposedForm069.makeSpec(adjusted,result,mapped);
 }
 static final class Action{
  String kind,mode,result,formula;JSONArray fields,implicit;boolean info;JSONObject spec;
  Action(String k){this(k,"create",null,null,null,null,false,null);}
  Action(String k,String m){this(k,m,null,null,null,null,false,null);}
  Action(String k,String m,JSONArray f,JSONArray i,String r,String v,boolean q,JSONObject s){kind=k;mode=m;fields=f;implicit=i;result=r;formula=v;info=q;spec=s;}
 }
 static Action resolve(String mode,JSONArray fields,JSONArray implicit,String result,String formula,boolean info){
  if(fields==null)return new Action("ask_fields",mode,null,new JSONArray(),result,formula,info,null);
  if(result==null||formula==null)return new Action("ask_formula",mode,fields,implicit,null,null,info,null);
  try{return new Action(info?"info":mode,mode,fields,implicit,result,formula,info,specFor(fields,implicit,result,formula));}
  catch(Exception e){return new Action("hold_bind",mode,fields,implicit,result,formula,info,null);}
 }
 static boolean active(JSONObject a){
  return a!=null&&a.length()==4&&KIND.equals(a.optString("kind"))&&Arrays.asList("source_ready","apk_ready").contains(a.optString("build_state"))&&a.optString("source_sha").matches("[a-f0-9]{64}")&&a.optString("archive_sha").matches("[a-f0-9]{64}");
 }
 static JSONObject plan(String mode,JSONArray fields,JSONArray implicit,String result,String formula,boolean info)throws Exception{
  need(Arrays.asList("create","create_build").contains(mode));if(implicit==null)implicit=new JSONArray();checkedFields(fields,implicit);
  need((result==null)==(formula==null));if(result!=null)need(resultLabel(result).equals(result)&&rawFormula(formula).equals(formula));
  return new JSONObject().put("kind",PLAN_KIND).put("mode",mode).put("fields",fields==null?JSONObject.NULL:fields).put("implicit",implicit).put("result",result==null?JSONObject.NULL:result).put("formula",formula==null?JSONObject.NULL:formula).put("info",info);
 }
 static boolean validPlan(JSONObject a){
  if(a==null||a.length()!=7||!PLAN_KIND.equals(a.optString("kind"))||!(a.opt("info") instanceof Boolean)||!a.has("fields")||!a.has("result")||!a.has("formula"))return false;
  try{
   Object r=a.get("result"),v=a.get("formula");if(r!=JSONObject.NULL&&!(r instanceof String)||v!=JSONObject.NULL&&!(v instanceof String))return false;
   plan(a.getString("mode"),a.isNull("fields")?null:a.getJSONArray("fields"),a.getJSONArray("implicit"),r==JSONObject.NULL?null:(String)r,v==JSONObject.NULL?null:(String)v,a.getBoolean("info"));return true;
  }catch(Exception e){return false;}
 }
 static boolean hasExpression(String raw){
  if(raw==null)return false;Matcher m=RESULT.matcher(raw);while(m.find())if(resultPrefix(m.group(1),raw.substring(m.end())))return true;return false;
 }
 static NativeFormIntent069.Head composedHead(String simple,boolean tail){
  NativeFormIntent069.Head parsed=NativeFormIntent069.headForm(simple,tail);if(parsed!=null)return parsed;
  boolean platform=find(NativeFormIntent069.PLATFORM,simple);String base=NativeFormIntent069.PLATFORM.matcher(simple).replaceFirst("").trim().replaceAll(" +"," ");
  Matcher m=CALC_PURPOSE.matcher(base);if(m.find()&&!find(NativeFormIntent069.EXTRA,base)&&!Pattern.compile("\\b(?:i|oraz)\\b").matcher(m.group()).find())return NativeFormIntent069.headForm(base.substring(0,m.start()).trim(),tail||platform);
  return null;
 }
 static Action newGoal(String text){
  if(text==null||text.trim().isEmpty()||text.length()>650)return null;
  String clean=text.trim().replaceAll("[ .!?]+$",""),head=clean,raw=null;Matcher marker=NativeFormIntent069.MARKER.matcher(clean);boolean marked=marker.find();
  if(marked){head=clean.substring(0,marker.start()).trim().replaceAll("[ ,;:]+$","");raw=clean.substring(marker.end()).trim();}
  else if(clean.contains(":")){int i=clean.indexOf(":");head=clean.substring(0,i);raw=clean.substring(i+1).trim();}
  if(raw==null){Matcher m=RESULT.matcher(clean);if(m.find()&&resultPrefix(m.group(1),clean.substring(m.end()))){head=clean.substring(0,m.start()).trim().replaceAll("[ ,;:]+$","");raw=clean.substring(m.start()).replaceAll("^[ ,;]+|[ ,;]+$","");}}
  boolean tail=false;if(raw!=null){Matcher p=NativeFormIntent069.PLATFORM_ORIG.matcher(raw);if(p.find()&&raw.substring(p.end()).replaceAll("[ .!?]+","").isEmpty()){tail=true;raw=raw.substring(0,p.start()).replaceAll("^[ ,;]+|[ ,;]+$","");}}
  String folded=norm(head);boolean cue=find(CUE,folded)||Pattern.compile("\\bformularz\\w*\\b").matcher(folded).find()&&find(CALC_PURPOSE,NativeFormIntent069.PLATFORM.matcher(folded).replaceFirst("").trim().replaceAll(" +"," ")),has=hasExpression(raw),direct=raw!=null&&raw.contains("=")&&raw.contains(";");
  if(!(cue||has||direct)||!find(FORM_NOUN,folded)||Pattern.compile("\\b(?:html|docx|pdf)\\b").matcher(folded).find())return null;
  String simple=CUE.matcher(folded).replaceAll(" ");NativeFormIntent069.Head parsed=composedHead(simple,tail);
  if(parsed==null&&(marked||raw!=null&&raw.contains(";"))&&(has||direct))parsed=composedHead(simple.replaceFirst("\\b(?:aplikacje|apke|program)\\b","formularz"),tail);
  if(parsed==null){
   String b=AppIntent069.LEAD.matcher(simple).replaceFirst("");Matcher m=AppIntent069.MODAL.matcher(b);if(m.lookingAt())b=b.substring(m.end());b=AppIntent069.PERSON.matcher(b).replaceFirst("");
   if(NativeFormIntent069.MAKE.matcher(b).lookingAt()&&(tail||find(NativeFormIntent069.PLATFORM,b)||b.contains("apk formularza")))return new Action("hold");return null;
  }
  String mode=parsed.mode;if(!safe(text))return new Action("hold",mode);
  try{Details d=splitDetails(raw==null?"":raw);Fields f=d.fields.isEmpty()?new Fields(null,new JSONArray()):fieldsWithImplicit(d.fields);return resolve(mode,f.fields,f.implicit,d.result,d.formula,parsed.info);}
  catch(Exception invalid){return new Action("hold",mode);}
 }
 static Action request(String text,JSONObject prior)throws Exception{
  Action fresh=newGoal(text);if(fresh!=null)return fresh;
  if(text==null||text.trim().isEmpty()||text.length()>650)return null;
  if(active(prior)||validPlan(prior))if(NativeTimerIntent069.newGoal(text)!=null||NativeCalcIntent069.newGoal(text)!=null||NativeFormIntent069.newGoal(text)!=null)return null;
  if(active(prior)){
   String control=AppIntent069.classify(text,NativeFormIntent069.shadow());
   if("hold".equals(control)){String b=AppIntent069.LEAD.matcher(norm(text)).replaceFirst("");Matcher m=AppIntent069.MODAL.matcher(b);if(m.lookingAt())b=b.substring(m.end());b=AppIntent069.PERSON.matcher(b).replaceFirst("");if(AppIntent069.APP_HEAD.matcher(b).lookingAt())return null;}
   if(Arrays.asList("build","build_info","status","test","install_info","hold").contains(control))return new Action(control);
  }
  if(validPlan(prior)){
   String control=AppIntent069.classify(text,NativeFormIntent069.shadow()),mode=prior.getString("mode"),r=prior.isNull("result")?null:prior.getString("result"),v=prior.isNull("formula")?null:prior.getString("formula");
   JSONArray f=prior.isNull("fields")?null:prior.getJSONArray("fields"),implicit=prior.getJSONArray("implicit");boolean info=prior.getBoolean("info");
   if(Arrays.asList("build","build_info","status","test","install_info").contains(control)){
    String body=AppIntent069.LEAD.matcher(norm(text)).replaceFirst("");Matcher modal=AppIntent069.MODAL.matcher(body);
    boolean pureStatus="status".equals(control)&&modal.lookingAt()&&!AppIntent069.PERSON.matcher(body.substring(modal.end())).lookingAt()&&!AppIntent069.PERSON_AFTER.matcher(body.substring(modal.end())).lookingAt();
    return resolve("build".equals(control)?"create_build":"status".equals(control)&&!pureStatus?"create":mode,f,implicit,r,v,!Arrays.asList("build","status").contains(control)||pureStatus);
   }
   String t=text.trim().replaceAll("[ .!?]+$","");
   if(!(NativeFormIntent069.MARKER.matcher(t).lookingAt()||NativeFormIntent069.TYPE_SUFFIX.matcher(t).matches()||NativeFormIntent069.TYPE_PREFIX.matcher(t).matches()||t.contains("=")||hasExpression(t)||!find(NativeFormIntent069.SPOKEN,norm(t))&&Pattern.compile("[,;]|\\b(?:i|oraz)\\b").matcher(norm(t)).find()))return null;
   if(!safe(text))return new Action("hold",mode);
   try{Details d=splitDetails(t);if(!d.fields.isEmpty()){Fields x=fieldsWithImplicit(d.fields);f=x.fields;implicit=x.implicit;}if(d.result!=null){r=d.result;v=d.formula;}return resolve(mode,f,implicit,r,v,info);}
   catch(Exception invalid){return new Action("hold",mode);}
  }
  return null;
 }
}
