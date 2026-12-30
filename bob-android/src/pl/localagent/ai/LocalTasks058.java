package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class LocalTasks058{
 static final int CAP=30,MAX_TEXT=160;
 static final String EMPTY="{\"next\":1,\"items\":[]}";
 static String fold(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
 static final class Command{final String act,arg;Command(String a,String b){act=a;arg=b;}}
 static Command request(String text){
  if(text==null||text.length()>8000)return null;Matcher m=Pattern.compile("(?ius)(?:dodaj|zapisz)\\s+zadanie\\s+do\\s+listy\\s*:\\s*(.*)").matcher(text.trim());if(m.matches())return new Command("add",m.group(1).trim());
  String t=fold(text).replaceFirst("(?<![ .!?])[ .!?]+$","");
  if(Arrays.asList("pokaz liste zadan","pokaz moje zadania","moja lista zadan").contains(t))return new Command("list","");
  m=Pattern.compile("(?:oznacz zadanie (\\d{1,9}) jako wykonane|zakoncz zadanie z listy (\\d{1,9}))").matcher(t);if(m.matches())return new Command("done",m.group(1)!=null?m.group(1):m.group(2));
  m=Pattern.compile("(?:otworz ponownie|przywroc) zadanie z listy (\\d{1,9})").matcher(t);if(m.matches())return new Command("reopen",m.group(1));
  m=Pattern.compile("usun zadanie z listy (\\d{1,9})").matcher(t);return m.matches()?new Command("remove",m.group(1)):null;
 }
 static boolean badTitle(String s){return s==null||s.trim().isEmpty()||s.length()>MAX_TEXT||s.matches("(?s).*\\p{Cntrl}.*")||Pattern.compile("(?i)\\b(?:haslo|password|token|klucz api|api key|pin|pesel|numer karty)\\b|\\b\\d{11}\\b|\\b(?:ghp_|github_pat_|tvly-)[\\w-]+").matcher(fold(s)).find();}
 static JSONObject validate(String raw)throws Exception{
  JSONObject o=new JSONObject(raw);Object n=o.opt("next");JSONArray rows=o.optJSONArray("items");if(!(n instanceof Integer)||((Integer)n)<1||((Integer)n)>999999999||rows==null||rows.length()>CAP)throw new IllegalArgumentException("state");int next=(Integer)n;Set<Integer> seen=new HashSet<>();
  for(int j=0;j<rows.length();j++){JSONObject r=rows.optJSONObject(j);if(r==null||!(r.opt("id") instanceof Integer)||r.getInt("id")<1||r.getInt("id")>=next||!seen.add(r.getInt("id"))||!(r.opt("done") instanceof Boolean)||!(r.opt("title") instanceof String)||badTitle(r.getString("title")))throw new IllegalArgumentException("item");}
  return o;
 }
 static String render(JSONArray rows)throws Exception{
  if(rows.length()==0)return "Lokalna lista zadań jest pusta. Napisz „Dodaj zadanie do listy: …”.";
  int done=0;StringBuilder out=new StringBuilder();for(int i=0;i<rows.length();i++){JSONObject r=rows.getJSONObject(i);boolean complete=r.getBoolean("done");if(complete)done++;out.append("\n").append(r.getInt("id")).append(". ").append(complete?"[wykonane]":"[otwarte]").append(" ").append(r.getString("title"));}
  return "Lokalna lista zadań: "+(rows.length()-done)+" otwartych, "+done+" wykonanych."+out+"\nTo lista do ręcznego zarządzania, nie zadania wykonywane w tle.";
 }
 static final class Result{final String state,answer;final boolean changed;Result(String s,String a,boolean c){state=s;answer=a;changed=c;}}
 static Result apply(String raw,Command cmd)throws Exception{
  JSONObject d=validate(raw);JSONArray rows=d.getJSONArray("items");String answer;
  if(cmd.act.equals("list"))return new Result(raw,render(rows),false);
  if(cmd.act.equals("add")){
   if(badTitle(cmd.arg))return new Result(raw,"Podaj zwykły opis zadania (maks. 160 znaków, bez danych dostępowych).",false);
   for(int i=0;i<rows.length();i++){JSONObject prior=rows.getJSONObject(i);if(!prior.getBoolean("done")&&fold(prior.getString("title")).equals(fold(cmd.arg)))return new Result(raw,"Takie otwarte zadanie już jest na liście: "+prior.getInt("id")+". Nie dodaję duplikatu.",false);}
   if(rows.length()>=CAP)return new Result(raw,"Lista jest pełna. Usuń niepotrzebne zadanie z listy przed dodaniem następnego.",false);
   int id=d.getInt("next");if(id>=999999999)return new Result(raw,"Limit numerów zadań osiągnięty.",false);
   d.put("next",id+1);rows.put(new JSONObject().put("id",id).put("title",cmd.arg).put("done",false));answer="Dodałem do lokalnej listy zadanie "+id+": "+cmd.arg+". Nie uruchamiam go automatycznie.";
  }else{
   int id=Integer.parseInt(cmd.arg),ix=-1;JSONObject r=null;for(int i=0;i<rows.length();i++)if(rows.getJSONObject(i).getInt("id")==id){r=rows.getJSONObject(i);ix=i;break;}
   if(r==null)return new Result(raw,"Nie ma zadania "+id+" na lokalnej liście.",false);
   if(cmd.act.equals("remove")){rows.remove(ix);answer="Usunąłem zadanie "+id+" z lokalnej listy.";}
   else if(cmd.act.equals("done")||cmd.act.equals("reopen")){boolean done=cmd.act.equals("done");String status=done?"wykonane":"otwarte";if(r.getBoolean("done")==done)return new Result(raw,"Zadanie "+id+" już jest "+status+".",false);r.put("done",done);answer="Oznaczyłem zadanie "+id+" jako "+status+".";}
   else throw new IllegalArgumentException("action");
  }
  return new Result(d.toString(),answer,true);
 }
}
