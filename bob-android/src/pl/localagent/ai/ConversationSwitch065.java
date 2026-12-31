package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;

/** Resume exact prior local artifacts or authorial text, not arbitrary history commands. */
final class ConversationSwitch065 {
 static final String MISSING="Nie widzę pasującego tekstu albo programu w bieżącej rozmowie i projekcie.";
 static final String STALE="Nie wróciłem do programu: nie potwierdziłem aktualnych bajtów. Wybierz właściwy projekt albo utwórz nową kopię.";
 static final String HELP="Wybierz zapisany program po nazwie. Niczego jeszcze nie zmieniam.";
 static final String NAME="[A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.html";
 static final Pattern RESUME=Pattern.compile("(?:wroc|powroc) do (?:(ostatniego|poprzedniego) )?(programu|kalkulatora|formularza)(?: ("+NAME.toLowerCase(Locale.ROOT)+"))?");
 static final class Cmd {String mode,kind,name;Cmd(String m,String k,String n){mode=m;kind=k;name=n;}}
 static final class Found{String answer,writing;JSONObject anchor;Found(String a,JSONObject b,String w){answer=a;anchor=b;writing=w;}}
 static Cmd request(String text){
  if(text==null||text.length()>160)return null;
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  if(Arrays.asList("pokaz konteksty rozmowy","do czego mozemy wrocic","pokaz zapisane programy").contains(t))return new Cmd("list",null,null);
  if(t.matches("(?:wroc|powroc) do (?:ostatniego|poprzedniego) (?:tekstu|opowiadania|odpowiedzi pisemnej)"))return new Cmd("writing",null,null);
  Matcher m=RESUME.matcher(t);if(!m.matches()||m.group(1)!=null&&m.group(3)!=null)return t.matches("(?:wroc|powroc) do (?:(?:ostatniego|poprzedniego) )?(?:programu|kalkulatora|formularza)\\b.*")?new Cmd("invalid",null,null):null;
  String k=m.group(2).equals("kalkulatora")?"calculator":m.group(2).equals("formularza")?"form":null;
  return new Cmd(m.group(1)==null?"select":"latest",k,m.group(3));
 }
 static Found select(JSONArray history,String project,Cmd c)throws Exception{
  LinkedHashMap<String,JSONObject> programs=new LinkedHashMap<>();String writing=null;JSONObject writingAnchor=null;
  if(c.mode.equals("invalid"))return new Found(HELP,null,null);
  for(int i=history.length()-1;i>=Math.max(0,history.length()-40);i--){
   JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset",false))break;if(!"assistant".equals(row.optString("role")))continue;
   JSONObject a=row.optJSONObject("anchor");if(a==null)continue;
   if("writing".equals(a.optString("kind"))&&writing==null){
    Object value=row.opt("content");if(value instanceof String){String s=(String)value;if(s.length()>0&&s.length()<=8000&&s.indexOf(0)<0){writing=s;writingAnchor=a;}}
   }
   String n=a.optString("name"),app=a.optString("app");
   if("local_app064".equals(a.optString("kind"))&&project!=null&&project.equals(a.optString("project"))&&
      Arrays.asList("calculator","form").contains(app)&&(c.kind==null||c.kind.equals(app))&&n.matches("(?i)"+NAME)){
    String key=n.toLowerCase(Locale.ROOT);
    if(!programs.containsKey(key))programs.put(key,a);
    else if(programs.get(key)!=null&&!programs.get(key).optString("name").equals(n))programs.put(key,null);
   }
  }
  ArrayList<String> labels=new ArrayList<>();int valid=0;for(JSONObject a:programs.values())if(a!=null){valid++;if(labels.size()<8)labels.add(a.optString("name"));}
  if(c.mode.equals("list")){
   if(labels.isEmpty()&&writing==null)return new Found(MISSING,null,null);
   return new Found("Konteksty zachowane w rozmowie (programy sprawdzę przed wznowieniem): "+(labels.isEmpty()?"brak programów":String.join("; ",labels)+(valid>8?"; …":""))+(writing!=null?". Możesz też wrócić do ostatniego tekstu.":"."),null,null);
  }
  if(c.mode.equals("writing"))return writing==null?new Found(MISSING,null,null):new Found("Wróciłem do ostatniego tekstu.",writingAnchor,writing);
  JSONObject a=c.name!=null?programs.get(c.name):((c.mode.equals("latest")||programs.size()==1)&&!programs.isEmpty()?programs.values().iterator().next():null);
  if(a!=null){JSONObject copy=new JSONObject(a.toString());copy.remove("preview");return new Found("",copy,null);}
  if(c.name!=null||c.mode.equals("latest")||labels.isEmpty())return new Found(MISSING,null,null);
  return new Found(HELP+" Dostępne: "+String.join(", ",labels),null,null);
 }
}
