package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ProjectTasks062{
 static final String KEY="project_tasks062",BAD="Nie zmieniłem listy zadań projektu. Sprawdź numer, treść lub pojemność listy.",PRIVATE="Nie zapisuję danych dostępowych, adresów e-mail ani identyfikatorów w zadaniach.";
 static class Command{String op,note;int id;Command(String o,String n,int i){op=o;note=n;id=i;}}
 static Command request(String t){
  Matcher add=Pattern.compile("(?iu)(?:dodaj|zapisz)\\s+zadanie\\s+(?:do|dla)\\s+(?:tego\\s+)?projektu\\s*:\\s*(.+)").matcher(t.trim());if(add.matches())return new Command("add",add.group(1),0);
  String s=NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(Arrays.asList("pokaz zadania projektu","co zostalo do zrobienia w projekcie","lista zadan projektu").contains(s))return new Command("list","",0);
  Matcher m=Pattern.compile("(?:oznacz zadanie projektu ([0-9]{1,6}) jako zrobione|wznow zadanie projektu ([0-9]{1,6})|usun zadanie projektu ([0-9]{1,6}))").matcher(s);
  if(m.matches())for(int i=1;i<=3;i++)if(m.group(i)!=null)return new Command(new String[]{"done","reopen","drop"}[i-1],"",Integer.parseInt(m.group(i)));return null;
 }
 static boolean privateNote(String s){return PersonalMemory.sensitive(s)||s.contains("@");}
 static boolean valid(String s){return !s.isEmpty()&&s.codePointCount(0,s.length())<=200&&s.equals(s.trim())&&!s.matches("(?s).*[\\p{Cc}\\p{Cf}].*")&&!privateNote(s);}
 static void require(boolean b)throws Exception{if(!b)throw new IllegalArgumentException(BAD);}
 static JSONObject load(String raw)throws Exception{
  require(raw!=null&&raw.length()<=150000);JSONObject d=new JSONObject(raw);require(d.length()<=12);Iterator<String> keys=d.keys();
  while(keys.hasNext()){String k=keys.next();require(k.matches("[a-f0-9]{64}"));JSONObject b=d.getJSONObject(k);require(b.length()==2&&b.has("next")&&b.has("rows")&&b.get("next") instanceof Integer);int next=b.getInt("next");JSONArray r=b.getJSONArray("rows");require(next>=1&&next<=1000000&&r.length()<=20);int last=0;
   for(int i=0;i<r.length();i++){JSONArray row=r.getJSONArray(i);require(row.length()==3&&row.get(0) instanceof Integer&&row.get(1) instanceof String&&row.get(2) instanceof Boolean);int id=row.getInt(0);require(id>last&&id<next&&valid(row.getString(1)));last=id;}
  }return d;
 }
 static class Result{String raw,answer;Result(String r,String a){raw=r;answer=a;}}
 static Result apply(String raw,String key,Command c){
  if(!key.matches("[a-f0-9]{64}"))return new Result(null,BAD);
  if(c.op.equals("add")&&!valid(c.note))return new Result(null,privateNote(c.note)?PRIVATE:BAD);
  try{JSONObject d=load(raw),b=d.optJSONObject(key);if(b==null)b=new JSONObject().put("next",1).put("rows",new JSONArray());JSONArray rows=b.getJSONArray("rows");String answer;
   if(c.op.equals("list")){int done=0;StringBuilder list=new StringBuilder();for(int i=0;i<rows.length();i++){JSONArray r=rows.getJSONArray(i);boolean complete=r.getBoolean(2);if(complete)done++;list.append("\n• ").append(r.getInt(0)).append(". ").append(complete?"[zrobione] ":"[otwarte] ").append(r.getString(1));}
    return new Result(null,"Zadania wybranego projektu: "+(rows.length()-done)+" otwarte, "+done+" zakończone."+list+"\nTo lokalna lista, nie automatycznie wykonana praca.");}
   if(c.op.equals("add")){int next=b.getInt("next");require(rows.length()<20&&(d.has(key)||d.length()<12)&&next<1000000);for(int i=0;i<rows.length();i++)if(rows.getJSONArray(i).getString(1).equalsIgnoreCase(c.note))return new Result(null,"Takie zadanie już jest na liście.");
    rows.put(new JSONArray().put(next).put(c.note).put(false));b.put("next",next+1);d.put(key,b);answer="Dodałem zadanie projektu nr "+next+". Nie uruchomiłem pracy.";}
   else{int at=-1;for(int i=0;i<rows.length();i++)if(rows.getJSONArray(i).getInt(0)==c.id)at=i;if(at<0)return new Result(null,"Nie ma zadania o takim numerze w wybranym projekcie.");
    if(c.op.equals("drop")){rows.remove(at);answer="Usunąłem zadanie projektu nr "+c.id+". Pliki bez zmian.";}
    else{boolean done=c.op.equals("done");rows.getJSONArray(at).put(2,done);answer="Zadanie projektu nr "+c.id+": "+(done?"zrobione (oznaczenie użytkownika).":"otwarte.");}}
   return new Result(d.toString(),answer);
  }catch(Exception e){return new Result(null,BAD);}
 }
}
