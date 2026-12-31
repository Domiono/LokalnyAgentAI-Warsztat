package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class GodotInputRepair067{
 static final String STALE="Konfiguracja sterowania, skrypty lub zakres projektu zmieniły się podczas kontroli. Ponów diagnozę.",BAD="Nie potwierdziłem bezpiecznego przypisania. Wymagam jawnej akcji używanej w skrypcie, klawisza A–Z, 0–9 lub Space oraz braku istniejącego przypisania lub konfliktu. Bez zmian.",BUSY=TraceNameRepair066.BUSY;
 static String[] request(String s){
  Matcher m=Pattern.compile("(?iu)(?:.+?[,;–—-]\\s*)?przypisz\\s+(?:klawisz\\s+)?(Space|[A-Z0-9])\\s+do\\s+akcji\\s+([A-Za-z_][A-Za-z0-9_.-]{0,79})(?:\\s+w\\s+Godot)?[.!?]?").matcher(s.trim());
  return m.matches()?new String[]{m.group(2),m.group(1).toUpperCase(Locale.ROOT)}:null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static Map<String,String> states(GodotInput054.Parsed p){Map<String,String> m=new LinkedHashMap<>();for(GodotInput054.Entry e:p.entries)m.put(e.name,e.status);return m;}
 static String inspect(String source,String action,String key)throws Exception{
  need(!action.startsWith("ui_")&&!action.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*"));
  int code=key.equals("SPACE")?32:key.charAt(0);GodotInput054.Parsed old=GodotInput054.parse(source);need(!old.partial);Map<String,String> before=states(old);
  List<String> rows=new ArrayList<>(Arrays.asList(source.split("(?<=\\n)",-1)));String nl=source.contains("\r\n")?"\r\n":"\n";
  List<Integer> sections=new ArrayList<>(),inputs=new ArrayList<>();
  for(int i=0;i<rows.size();i++){Matcher m=GodotInput054.HEADER.matcher(rows.get(i).replaceFirst("\\r?\\n$",""));if(m.matches()){sections.add(i);if(m.group(1).equals("input"))inputs.add(i);}}
  need(inputs.size()<=1);String event="Object(InputEventKey,\"physical_keycode\":"+code+")",entry=action+"={"+nl+"\"deadzone\": 0.5,"+nl+"\"events\": ["+event+"]"+nl+"}"+nl;
  String changed;
  if(inputs.isEmpty()){
   need(before.isEmpty());changed=source+(source.endsWith("\n")||source.endsWith("\r")?"":nl)+nl+"[input]"+nl+nl+entry;
  }else{
   int start=inputs.get(0),end=rows.size();for(int i:sections)if(i>start){end=i;break;}
   String block=String.join("",rows.subList(start+1,end));
   Matcher objects=Pattern.compile("Object\\(InputEventKey[^)]*\\)").matcher(block);int count=0;
   while(objects.find()){count++;Matcher codes=Pattern.compile("\"(?:physical_keycode|keycode)\"\\s*:\\s*([0-9]+)").matcher(objects.group());boolean found=false;while(codes.find()){found=true;need(Long.parseLong(codes.group(1))!=code);}need(found);}
   need((block.length()-block.replace("Object(InputEventKey","").length())/"Object(InputEventKey".length()==count);
   if(!before.containsKey(action)){
    if(end==rows.size()&&!source.endsWith("\n")&&!source.endsWith("\r"))entry=nl+entry;
    rows.add(end,entry+nl);
   }else{
    need(before.get(action).equals("empty"));int hit=-1,stop=end;
    for(int i=start+1;i<end;i++){Matcher m=GodotInput054.ACTION.matcher(rows.get(i).replaceFirst("\\r?\\n$",""));if(m.matches()){
     if(m.group(1).equals(action)){need(hit<0);hit=i;}else if(hit>=0){stop=i;break;}
    }}
    need(hit>=0);int at=-1;
    for(int i=hit+1;i<stop;i++)if(rows.get(i).matches("\\s*\"events\"\\s*:\\s*\\[\\s*\\]\\s*,?\\s*")){need(at<0);at=i;}
    need(at>=0);rows.set(at,rows.get(at).replaceFirst("\\[\\s*\\]",Matcher.quoteReplacement("["+event+"]")));
   }
   changed=String.join("",rows);
  }
  GodotInput054.Parsed after=GodotInput054.parse(changed);Map<String,String> result=states(after);need(!after.partial&&"bound".equals(result.get(action)));
  for(Map.Entry<String,String> e:before.entrySet())if(!e.getKey().equals(action))need(e.getValue().equals(result.get(e.getKey())));
  return changed;
 }
 static class Result{String answer,path="project.godot",source,next,marker;Result(String a,String s,String n,String m){answer=a;source=s;next=n;marker=m;}}
 static Result scan(String task,String source,List<String> files,String project,ProjectAudit052.Reader reader)throws Exception{
  String[] q=request(task);need(q!=null);int hits=0,count=0,total=source.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;StringBuilder marks=new StringBuilder();
  for(String p:files)if(p.endsWith(".gd")){
   need(++count<=48);byte[] raw=ProjectAudit052.read(reader,p);total+=raw.length;need(total<2000000);String body=TraceAudit052.text(raw);
   need(!Pattern.compile("\\bInputMap\\s*\\.\\s*(?:add_action|erase_action|action_add_event|action_erase_event|action_erase_events|action_set_deadzone|load_from_project_settings)\\s*\\(").matcher(body).find());
   GodotInputUsage054.Hits found=GodotInputUsage054.usages(body);need(!found.partial);for(GodotInputUsage054.Hit h:found.rows)if(q[0].equals(h.action))hits++;
   marks.append(p).append("\n").append(ProjectAudit052.hash(raw)).append("\n");need(Arrays.equals(raw,ProjectAudit052.read(reader,p)));
  }
  need(hits>0&&count>0);String next=inspect(source,q[0],q[1]),marker=ExampleMemory059.digest(project+"\n"+String.join("\n",files)+"\n"+marks+"\n"+source+"\n"+next);
  return new Result("Akcja "+q[0]+" występuje w skryptach ("+hits+" wywołań). Przygotowałem przypisanie fizycznego klawisza "+q[1]+" w project.godot, bez zmiany innych akcji. Kontrola statyczna, nie test urządzenia. Zatwierdź zapis.",source,next,marker);
 }
}
