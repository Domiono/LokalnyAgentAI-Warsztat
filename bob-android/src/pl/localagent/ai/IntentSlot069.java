package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact ordered learned body with a new typed local filename, explicit confirmation. */
final class IntentSlot069{
 static final String KEY="intent_slot069",HOLD="Nie potwierdziłem tej zapamiętanej intencji dla wskazanego pliku. Niczego nie odczytałem.",AMBIG="Kilka zapamiętanych znaczeń pasuje do tego sformułowania. Podaj dokładny odczyt; nie zgaduję i niczego nie odczytałem.",STALE="Propozycja zapamiętanego odczytu nie jest już aktualna. Ponów pytanie; niczego nie odczytałem.";
 static final Set<String> ACCEPT=new HashSet<>(Arrays.asList("tak odczytaj","tak, odczytaj","odczytaj ten plik")),DECLINE=new HashSet<>(Arrays.asList("nie","anuluj","nie, anuluj"));
 static final String LEAD="(?:sprawd[źz]|poka[zż]|odczytaj|zweryfikuj|chcia[łl]bym zobaczy[ćc]|chcia[łl]abym zobaczy[ćc]|poprosz[ęe] o|prosz[ęe] poka[zż]|czy mo[zż]esz pokaza[ćc]|czy m[oó]g[łl]by[śs] pokaza[ćc]|czy mog[łl]aby[śs] pokaza[ćc])";
 static final Pattern DENY=Pattern.compile("\\b(?:nie|bez|zamiast|oprocz|chyba|gdyby|jesli|tylko|porownaj|roznica|i|oraz|potem)\\b");
 static String norm(String text){return NaturalChat.fold(text).replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$","");}
 static String body(String text){String s=NaturalChat.fold(text).replaceAll("\\s+"," ").trim();return s.matches("[a-z0-9][a-z0-9 -]{3,99}")&&!DENY.matcher(s).find()&&!IntentRetrieve066.BLOCK.matcher(s).find()&&s.split(" ").length>=2&&s.split(" ").length<=9?s:null;}
 static String learnedBody(String phrase){Matcher m=Pattern.compile("(?iu)(?:sprawd[źz]|poka[zż]|odczytaj|zweryfikuj) (.+)").matcher(IntentCorrections066.clean(phrase));return m.matches()?body(m.group(1)):null;}
 static String[] parse(String text){
  if(text==null||text.length()>350||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text)||text.matches("(?s).*[\\x00-\\x1f].*"))return null;
  Matcher m=Pattern.compile("(?iu)"+LEAD+"\\s+(.+?)\\s+(?:w|dla|z) pliku\\s+([A-Za-z0-9_./-]{1,160}\\.[A-Za-z0-9]{1,8})[.!?]?").matcher(text.trim());
  if(!m.matches())return null;String b=body(m.group(1));return b==null?null:new String[]{b,m.group(2)};
 }
 static class Match {String key,path,error;JSONArray row;Match(String k,String p,JSONArray r){key=k;path=p;row=r;}Match(String e){error=e;}}
 static Match match(String raw,String project,String text)throws Exception{
  String[] q=parse(text);return q==null?null:matchBody(raw,project,q[0],q[1]);
 }
 static Match matchBody(String raw,String project,String body,String path)throws Exception{
  JSONObject rows=IntentCorrections066.load(raw).optJSONObject(project);if(rows==null)return null;
  Match result=null;
  for(Iterator<String> it=rows.keys();it.hasNext();){String key=it.next();JSONArray row=rows.getJSONArray(key);if(!body.equals(learnedBody(row.getString(0)))||!IntentCorrections066.phraseOk(row.getString(0)))continue;if(result!=null)return new Match(AMBIG);result=new Match(key,path,row);}
  return result;
 }
 static class Prepared {String key,error;IntentCorrections066.Transfer transfer;Prepared(String k,IntentCorrections066.Transfer t){key=k;transfer=t;}Prepared(String e){error=e;}}
 static Prepared prepare(String raw,String hr,String project,String text,IntentCorrections066.Exists exists)throws Exception{
  Match m=match(raw,project,text);if(m==null)return null;if(m.error!=null)return new Prepared(m.error);
  if(IntentHealth067.blocked(hr,project,m.row))return new Prepared(IntentHealth067.HELD);
  try{IntentCorrections066.Transfer t=IntentCorrections066.transferCommand(m.row,m.path);if(!exists.check(t.source.path)||!exists.check(t.dest.path))return new Prepared(HOLD);return new Prepared(m.key,t);}catch(Exception e){return new Prepared(HOLD);}
 }
 static JSONObject anchor(String raw,String hr,String project,String text,Prepared p)throws Exception{return new JSONObject().put("kind","local_chat_history").put("scope",KEY).put("project",project).put("lesson",p.key).put("source",ExampleMemory059.digest(text)).put("version",ExampleMemory059.digest(raw)).put("health",ExampleMemory059.digest(hr)).put("command",ExampleMemory059.digest(p.transfer.command));}
 static boolean matches(JSONObject a,String raw,String hr,String project,String text,Prepared p)throws Exception{return p!=null&&p.error==null&&GoalContract068.canonical(a).equals(GoalContract068.canonical(anchor(raw,hr,project,text,p)));}
 static String preview(Prepared p){return "Rozpoznałem ten sam zapamiętany cel dla nowego pliku. Proponuję lokalny odczyt:\n"+p.transfer.command+"\nNapisz „Tak, odczytaj”, aby sprawdzić bieżący wynik. Nie odczytałem jeszcze treści.";}
}
