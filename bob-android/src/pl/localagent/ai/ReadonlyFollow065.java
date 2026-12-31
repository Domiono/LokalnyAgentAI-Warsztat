package pl.localagent.ai;
import java.util.regex.*;
import org.json.*;

final class ReadonlyFollow065 {
 static final String HOLD="Nie zmieniam kontekstu odczytu. Najpierw wykonaj jedno sprawdzenie pliku CSV, JSON, GLB lub SHA-256 w bieżącym projekcie.";
 static final String BAD="Nie potwierdziłem nowego odczytu. Podaj plik właściwego typu albo prawidłowy nagłówek CSV.";
 static final Pattern FILE=Pattern.compile("(?iu)(?:a |teraz )(?:(?:w |dla )pliku|plik) ([A-Za-z0-9_./-]{1,160})[?!.]?"),COLUMN=Pattern.compile("(?iu)(?:a |teraz )kolumn(?:a|ę|e|y) ([A-Za-z0-9_ąćęłńóśźż .-]{1,80})[?!.]?");
 static class Cmd{String mode,value;Cmd(String m,String v){mode=m;value=v;}}
 static class Step{String command,kind;String[] args;Step(String c,String k,String[] a){command=c;kind=k;args=a;}}
 static Cmd request(String text){
  if(text==null||text.length()>240)return null;Matcher m=FILE.matcher(text.trim());if(m.matches())return new Cmd("file",m.group(1).replaceFirst("[.!?]+$",""));
  m=COLUMN.matcher(text.trim());return m.matches()?new Cmd("column",m.group(1).trim().replaceFirst("[.]+$","")):null;
 }
 static Step parse(String cmd){
  if(cmd==null||cmd.length()>240||PersonalMemory.sensitive(cmd)||!ProjectReadPolicy.scrub(cmd).equals(cmd))return null;
  String[] csv=CsvStats054.request(cmd),hash=FileHash055.request(cmd);String json=JsonKeys052.requested(cmd),glb=GlbBounds059.request(cmd);
  int n=(csv==null?0:1)+(hash==null?0:1)+(json==null?0:1)+(glb==null?0:1);if(n!=1)return null;
  return csv!=null?new Step(cmd,"csv",csv):hash!=null?new Step(cmd,"hash",hash):json!=null?new Step(cmd,"json",new String[]{json}):new Step(cmd,"glb",new String[]{glb});
 }
 static Step rewrite(Step p,Cmd c){
  if(p==null)return null;String q,path=p.args[0],value=c.value;
  if(c.mode.equals("column")){if(!p.kind.equals("csv")||value.isEmpty())return null;q="Podsumuj kolumnę "+value+" w pliku "+path;}
  else{
   String v=value.toLowerCase(java.util.Locale.ROOT);
   switch(p.kind){
    case "csv":if(!v.endsWith(".csv"))return null;q="Podsumuj kolumnę "+p.args[1]+" w pliku "+value;break;
    case "json":if(!v.endsWith(".json"))return null;q="Sprawdź duplikaty kluczy w pliku "+value;break;
    case "glb":if(!v.endsWith(".glb"))return null;q="Sprawdź wymiary siatek GLB w pliku "+value;break;
    case "hash":q="Sprawdź SHA-256 pliku "+value;break;
    default:return null;
   }
  }
  Step next=parse(q);return next!=null&&next.kind.equals(p.kind)?next:null;
 }
 static Step previous(JSONArray history,JSONObject anchor,String project){
  if(anchor==null||project==null||!"project_read".equals(anchor.optString("kind"))||!project.equals(anchor.optString("project")))return null;
  JSONObject last=history.optJSONObject(history.length()-1),before=history.optJSONObject(history.length()-2);
  if(last==null||before==null||last.optBoolean("context_reset")||before.optBoolean("context_reset")||!"assistant".equals(last.optString("role"))||!"user".equals(before.optString("role")))return null;
  if(anchor.has("readonly_follow065"))return parse(anchor.optString("readonly_follow065",null));
  return parse(before.optString("content",null));
 }
}
