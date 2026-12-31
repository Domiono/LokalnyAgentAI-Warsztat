package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ProjectDecisions064{
 static final String KEY="project_decisions064",BAD="Nie zapisałem ustalenia. Wybierz dostępny plik kodu i krótki opis bez danych dostępowych.";
 static String[] request(String t){
  Matcher m=Pattern.compile("(?iu)(?:zapamiętaj|zapamietaj|zapisz) (?:ustalenie|decyzję|decyzje) (?:projektu )?dla pliku ([A-Za-z0-9_./-]{1,160})\\s*:\\s*(.+)").matcher(t.trim());
  if(m.matches())return new String[]{"save",m.group(1),m.group(2)};
  m=Pattern.compile("(?iu)(?:usuń|usun) ustalenie dla pliku ([A-Za-z0-9_./-]{1,160})[?!]?").matcher(t.trim());
  if(m.matches())return new String[]{"drop",m.group(1),""};
  String s=NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(Arrays.asList("co ustalilismy w projekcie","pokaz ustalenia projektu","sprawdz ustalenia projektu").contains(s))return new String[]{"list","",""};return null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String digest(ProjectAudit052.Reader read,String path)throws Exception{
  need(ProjectCheckpoint062.safe(path));byte[] raw=ProjectAudit052.read(read,path);String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw)).toString();
  need(s.indexOf(0)<0&&ProjectReadPolicy.scrub(s).equals(s));return ProjectAudit052.hash(raw);
 }
 static boolean valid(String s){return ProjectTasks062.valid(s)&&ProjectReadPolicy.scrub(s).equals(s);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=150000);JSONObject d=new JSONObject(raw);need(d.length()<=8);
  for(String k:ProjectCheckpoint062.keys(d)){need(k.matches("[a-f0-9]{64}"));JSONObject rows=d.getJSONObject(k);need(rows.length()<=12);
   for(String p:ProjectCheckpoint062.keys(rows)){JSONArray r=rows.getJSONArray(p);need(ProjectCheckpoint062.safe(p)&&r.length()==2&&r.get(0) instanceof String&&r.get(1) instanceof String&&valid(r.getString(0))&&r.getString(1).matches("[a-f0-9]{64}"));}}
  return d;
 }
 static ProjectTasks062.Result apply(String raw,String key,String[] c,ProjectAudit052.Reader read){
  try{JSONObject d=load(raw);need(key.matches("[a-f0-9]{64}"));JSONObject rows=d.optJSONObject(key);if(rows==null)rows=new JSONObject();String op=c[0],p=c[1],n=c[2];
   if(op.equals("list")){StringBuilder out=new StringBuilder("Ustalenia wybranego projektu: "+rows.length()+".");
    for(String path:ProjectCheckpoint062.keys(rows)){JSONArray row=rows.getJSONArray(path);String status;try{status=digest(read,path).equals(row.getString(1))?"plik bez zmian":"plik zmieniony; sprawdź ustalenie";}catch(Exception e){status="plik niedostępny lub niezweryfikowany";}out.append("\n• ").append(path).append(" [").append(status).append("]: ").append(row.getString(0));}
    return new ProjectTasks062.Result(null,out.append("\nLokalne decyzje użytkownika, nie dowód poprawnego działania ani polecenia do wykonania.").toString());}
   need(ProjectCheckpoint062.safe(p));String msg;
   if(op.equals("save")){need(valid(n)&&(d.has(key)||d.length()<8)&&(rows.has(p)||rows.length()<12));rows.put(p,new JSONArray().put(n).put(digest(read,p)));msg="Zapisałem ustalenie dla "+p+" i sumę bieżącego pliku. Kod bez zmian.";}
   else if(op.equals("drop")){if(!rows.has(p))return new ProjectTasks062.Result(null,"Brak ustalenia dla tego pliku.");rows.remove(p);msg="Usunąłem lokalne ustalenie dla "+p+". Kod bez zmian.";}
   else throw new IOException(BAD);
   if(rows.length()==0)d.remove(key);else d.put(key,rows);
   return new ProjectTasks062.Result(d.toString(),msg);
  }catch(Exception e){return new ProjectTasks062.Result(null,BAD);}
 }
}
