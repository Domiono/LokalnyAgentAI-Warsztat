package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.IOException;

/** Private in-chat bounded verification of all explicit Python traceback frames. */
final class PastedTrace065 {
 static final String BAD="Nie potwierdziłem pojedynczego pełnego tracebacku Pythona. Wklej raport od Traceback do ostatniego typu wyjątku wraz z wierszami kodu.";
 static final String STALE="Projekt lub odczytane pliki zmieniły się podczas kontroli. Wklej aktualny raport ponownie.";
 static final String LABEL="Sprawdź wklejony traceback Pythona (surowa treść nie jest zapisywana)";
 static String request(String text){
  if(text==null||text.length()>8000)return null;
  String t=text.replace("\r\n","\n");String[] lines=t.split("\n",-1);
  if(lines[0].equals(DivisionTrace059.PY))return t;
  if(lines.length>1&&lines[1].equals(DivisionTrace059.PY)&&Arrays.asList("co jest nie tak","co sie stalo","co oznacza ten blad","sprawdz ten blad","zdiagnozuj ten blad","pomoz mi naprawic ten blad").contains(NaturalChat.fold(lines[0]).trim().replaceAll("\\s+"," ").replaceAll("[ .!?:]+$","")))return String.join("\n",Arrays.asList(lines).subList(1,lines.length));
  for(String row:lines)if(row.trim().equals(DivisionTrace059.PY))return "";
  return null;
 }
 static class Frame{final String ref,fragment;Frame(String r,String f){ref=r;fragment=f;}}
 static class Result{final String answer;final Map<String,byte[]> snapshot;Result(String a,Map<String,byte[]> s){answer=a;snapshot=s;}}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static Result inspect(String text,List<String> files,ProjectAudit052.Reader reader)throws Exception{
  need(text!=null&&!text.isEmpty()&&text.indexOf(0)<0&&!text.contains("\r"));
  String[] rows=text.replaceFirst("^\\n+","").split("\n");
  need(rows.length>=4&&rows.length<=200&&rows[0].equals(DivisionTrace059.PY));
  int headers=0;for(String r:rows)if(r.equals(DivisionTrace059.PY))headers++;need(headers==1);
  Matcher end=TraceReference059.END.matcher(rows[rows.length-1]);need(end.matches());
  DocsLookup059.Request item=DocsLookup059.request("Wyjaśnij "+end.group(1)+" w Pythonie");need(item!=null&&item.name.equals(end.group(1)));
  List<Frame> frames=new ArrayList<>();
  for(int i=1;i<rows.length-1;){
   need(TraceReference059.FRAME.matcher(rows[i]).matches()&&i+1<rows.length-1&&rows[i+1].startsWith("    "));
   String fragment=rows[i+1].trim();need(!fragment.isEmpty()&&fragment.length()<=600&&!fragment.startsWith("#"));
   frames.add(new Frame(rows[i],fragment));need(frames.size()<=25);
   i+=2;while(i<rows.length-1&&rows[i].matches("[ \\t~^]+"))i++;
  }
  Map<String,byte[]> snapshot=new TreeMap<>();List<String> body=new ArrayList<>();int verified=0;TraceAudit052.Location last=null;
  for(int i=0;i<frames.size();i++){
   Frame f=frames.get(i);List<TraceAudit052.Location> hits=TraceAudit052.locations(f.ref,files);
   if(hits.size()!=1||!FunctionProbe059.safe(hits.get(0).path))continue;
   TraceAudit052.Location h=hits.get(0);String[] code;
   try{if(!snapshot.containsKey(h.path))snapshot.put(h.path,ProjectAudit052.read(reader,h.path));code=TraceAudit052.text(snapshot.get(h.path)).split("\\r?\\n",-1);}catch(Exception e){continue;}
   String label="Ramka "+(i+1)+"/"+frames.size()+": "+ProjectAudit052.label(h.path)+":"+h.line;
   if(h.line<=code.length&&h.line>0&&code[h.line-1].trim().equals(f.fragment)){body.add(label+" — zgodna z bieżącym kodem.");verified++;if(i==frames.size()-1)last=h;}
   else body.add(label+" — fragment niezgodny z bieżącym kodem.");
  }
  StringBuilder out=new StringBuilder("Traceback Python: "+item.name+"; ramki "+frames.size()+", lokalnie potwierdzone "+verified+"/"+frames.size()+".");
  for(int i=0;i<Math.min(12,body.size());i++)out.append("\n").append(body.get(i));
  if(body.size()>12)out.append("\nPokazuję pierwszych 12 dopasowanych ramek.");
  if(last!=null)out.append("\nOstatnia ramka zgodna: ").append(ProjectAudit052.label(last.path)).append(":").append(last.line).append(". To miejsce wystąpienia wyjątku, nie potwierdzona przyczyna.\n").append(DocsLookup059.local(item,last.line));
  else out.append("\nOstatnia ramka nie jest potwierdzona; nie wskazuję przyczyny.");
  return new Result(out.append("\nNie wyświetlam treści błędu ani bezwzględnych ścieżek. Nie uruchomiłem kodu, nie zmieniłem plików i nie wysłałem raportu.").toString(),snapshot);
 }
}
