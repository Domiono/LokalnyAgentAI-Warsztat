package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** User-owned project budget, no historical acceptance or physical performance inference. */
final class ModelBudget069{
 static final String KEY="model_budget069",BAD="Nie potwierdziłem budżetu modeli lub lokalnego odczytu GLB. Podaj jawne liczby i właściwy projekt. Nie zmieniam plików ani pamięci.",MISSING="Nie mam zapamiętanego budżetu modeli dla tego projektu.",STALE="Projekt, budżet lub plik zmieniły się podczas kontroli. Nie potwierdzam wyniku.";
 static final String PATH="[A-Za-z0-9_./-]{1,155}\\.glb";
 static class Command{String mode,a,b;int mem,tri;Command(String m,String x,String y,int i,int j){mode=m;a=x;b=y;mem=i;tri=j;}}
 static Command request(String text){
  if(text==null||text.length()>400)return null;String t=text.trim().replaceFirst("[.!?]+$","");
  Matcher m=Pattern.compile("(?iu)(zapami[ęe]taj|zmie[ńn]) bud[żz]et modeli na telefon:\\s*([1-9][0-9]{0,3}) MiB i ([1-9][0-9]{0,6}) tr[oó]jk[ąa]t[oó]w").matcher(t);
  if(m.matches())return new Command(NaturalChat.fold(m.group(1)).equals("zmien")?"replace":"save",null,null,Integer.parseInt(m.group(2)),Integer.parseInt(m.group(3)));
  if(NaturalChat.fold(t).equals("pokaz budzet modeli na telefon"))return new Command("show",null,null,0,0);
  if(NaturalChat.fold(t).equals("usun budzet modeli na telefon"))return new Command("drop",null,null,0,0);
  m=Pattern.compile("(?iu)sprawd[źz] (?:model )?("+PATH+") wed[łl]ug zapami[ęe]tanego bud[żz]etu").matcher(t);
  if(m.matches())return new Command("check",m.group(1),null,0,0);
  m=Pattern.compile("(?iu)por[oó]wnaj modele ("+PATH+") i ("+PATH+") wed[łl]ug zapami[ęe]tanego bud[żz]etu").matcher(t);
  return m.matches()?new Command("compare",m.group(1),m.group(2),0,0):null;
 }
 static boolean safe(String p){return p!=null&&p.matches("(?i)"+PATH)&&ProjectRoutines065.safePath(p)&&!PersonalMemory.sensitive(p)&&ProjectReadPolicy.scrub(p).equals(p);}
 static boolean valid(int a,int b){return a>=1&&a<=9999&&b>=1&&b<=9999999;}
 static void need(boolean b)throws Exception{if(!b)throw new java.io.IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=10000);JsonFormat052.validate(raw);JSONObject data=new JSONObject(raw);need(data.length()<=24);
  Iterator<String> keys=data.keys();while(keys.hasNext()){String k=keys.next();JSONArray row=data.getJSONArray(k);need(k.matches("[a-f0-9]{64}")&&row.length()==2&&row.get(0) instanceof Integer&&row.get(1) instanceof Integer&&valid(row.getInt(0),row.getInt(1)));}
  return data;
 }
 static String label(JSONArray r)throws Exception{return "Budżet użytkownika w tym projekcie: tekstury "+r.getInt(0)+" MiB (szacowane RGBA8 z mipmapami), trójkąty "+r.getInt(1)+" w instancjach. To Twój limit, nie pomiar FPS ani rzeczywistej pamięci GPU.";}
 static class Result{String answer,updated;JSONArray budget;Result(String a,String u,JSONArray b){answer=a;updated=u;budget=b;}Result(String a,String u){this(a,u,null);}Result(String a){this(a,null);}}
 static Result apply(String raw,String project,Command c)throws Exception{
  need(project.matches("[a-f0-9]{64}"));JSONObject data=load(raw);JSONArray prior=data.optJSONArray(project);
  if("show".equals(c.mode))return new Result(prior==null?MISSING:label(prior));
  if("drop".equals(c.mode)){
   if(prior==null)return new Result(MISSING);data.remove(project);return new Result("Usunąłem budżet modeli tego projektu. Pliki bez zmian.",data.toString());
  }
  if(Arrays.asList("save","replace").contains(c.mode)){
   need(valid(c.mem,c.tri));JSONArray value=new JSONArray().put(c.mem).put(c.tri);
   if(prior!=null&&!prior.toString().equals(value.toString())&&"save".equals(c.mode))return new Result("Inny budżet jest już zapisany. Napisz „Zmień budżet modeli na telefon”, by jawnie go zastąpić.");
   if(prior==null&&("replace".equals(c.mode)||data.length()>=24))return new Result("replace".equals(c.mode)?MISSING:BAD);
   data.put(project,value);String updated=data.toString();load(updated);
   return new Result("Zapamiętałem Twój budżet modeli. "+label(value),updated.equals(raw)?null:updated);
  }
  need(Arrays.asList("check","compare").contains(c.mode)&&safe(c.a)&&(!"compare".equals(c.mode)||safe(c.b)&&!c.a.equals(c.b)));
  return prior==null?new Result(MISSING):new Result(label(prior),null,prior);
 }
}
