package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Metadata-only selection of one missing typed target from a verified learned intent. */
final class IntentScope069{
 static final String KEY="intent_scope069",HOLD="Nie potwierdziłem kompletnego zestawu nowych plików dla zapamiętanego odczytu. Podaj dokładną nazwę pliku; niczego jeszcze nie odczytałem.",STALE="Lista plików lub zapamiętane znaczenie zmieniły się. Ponów pytanie; niczego jeszcze nie odczytałem.";
 static String parse(String text){
  if(text==null||text.length()>350||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text)||text.matches("(?s).*[\\x00-\\x1f].*"))return null;
  Matcher m=Pattern.compile("(?iu)"+IntentSlot069.LEAD+"\\s+(.+?)\\s+(?:w (?:nowym|innym) pliku|dla (?:nowego|innego) pliku)(?: (?:tego projektu|z (?:tego|bie[żz][ąa]cego) projektu))?[.!?]?").matcher(text.trim());
  return m.matches()?IntentSlot069.body(m.group(1)):null;
 }
 interface Inventory{List<String> files(String ext)throws Exception;}
 static class Prepared{String key,error;List<IntentCorrections066.Transfer> choices;Prepared(String k,List<IntentCorrections066.Transfer> c){key=k;choices=c;}Prepared(String e){error=e;}}
 static Prepared prepare(String raw,String hr,String project,String text,Inventory inventory,IntentCorrections066.Exists exists)throws Exception{
  String b=parse(text);if(b==null)return null;IntentSlot069.Match m=IntentSlot069.matchBody(raw,project,b,null);if(m==null)return null;if(m.error!=null)return new Prepared(m.error);
  if(IntentHealth067.blocked(hr,project,m.row))return new Prepared(IntentHealth067.HELD);
  try{
   IntentCorrections066.Target source=IntentCorrections066.target(m.row.getString(1));String ext=IntentCorrections066.suffix(source.path);
   if(!source.fingerprint.equals(m.row.getString(2))||!Arrays.asList(".csv",".json",".glb",".zip",".png",".wav").contains(ext)||!exists.check(source.path))return new Prepared(HOLD);
   List<String> names=inventory.files(ext);if(names==null)return new Prepared(HOLD);List<IntentCorrections066.Transfer> plans=new ArrayList<>();
   for(String n:names){if(n.equalsIgnoreCase(source.path))continue;IntentCorrections066.Transfer t=IntentCorrections066.transferCommand(m.row,n);if(!n.equals(t.dest.path)||!exists.check(n))return new Prepared(HOLD);plans.add(t);}
   if(plans.isEmpty()||plans.size()>6)return new Prepared(HOLD);
   return new Prepared(m.key,plans);
  }catch(Exception e){return new Prepared(HOLD);}
 }
 static JSONObject anchor(String raw,String hr,String project,String text,Prepared p)throws Exception{
  JSONArray options=new JSONArray();for(IntentCorrections066.Transfer t:p.choices)options.put(new JSONArray().put(t.dest.path).put(ExampleMemory059.digest(t.command)));
  return new JSONObject().put("kind","local_chat_history").put("scope",KEY).put("project",project).put("lesson",p.key).put("source",ExampleMemory059.digest(text)).put("version",ExampleMemory059.digest(raw)).put("health",ExampleMemory059.digest(hr)).put("options",options);
 }
 static boolean matches(JSONObject a,String raw,String hr,String project,String text,Prepared p)throws Exception{return p!=null&&p.error==null&&GoalContract068.canonical(a).equals(GoalContract068.canonical(anchor(raw,hr,project,text,p)));}
 static Integer choice(String text){
  String t=IntentSlot069.norm(text);if(IntentSlot069.DECLINE.contains(t))return -1;if(IntentSlot069.ACCEPT.contains(t))return 0;
  Matcher m=Pattern.compile("odczytaj plik ([1-6])").matcher(t);return m.matches()?Integer.parseInt(m.group(1)):null;
 }
 static String preview(Prepared p){
  if(p.choices.size()==1)return "Znalazłem jeden inny plik tego samego typu dla zapamiętanego celu. Proponuję lokalny odczyt:\n"+p.choices.get(0).command+"\nNapisz „Tak, odczytaj”. Nie odczytałem jeszcze treści.";
  StringBuilder out=new StringBuilder("Znalazłem inne pliki tego samego typu ("+p.choices.size()+") dla zapamiętanego celu. Nie zgaduję, który wybierasz:");
  int i=0;for(IntentCorrections066.Transfer t:p.choices)out.append("\n").append(++i).append(". ").append(t.command);
  return out.append("\nNapisz np. „Odczytaj plik 2”, aby wykonać wyłącznie ten odczyt. Nie odczytałem jeszcze treści.").toString();
 }
}
