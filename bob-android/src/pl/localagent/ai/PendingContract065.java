package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.IOException;

/** Read-only, bounded cross-module review of staged Python signature changes. */
final class PendingContract065 {
 static final String BAD="Nie potwierdziłem wpływu poprawki na inne pliki. Potrzebuję jednej oczekującej poprawki istniejącego, płaskiego modułu Python.",STALE="Plik, lista plików lub propozycja zmieniły się podczas kontroli. Powtórz sprawdzenie.";
 static final String ID=PythonCallAudit064.ID;
 static final Pattern MOD=Pattern.compile(ID+"\\.py"),FROM=Pattern.compile("from ("+ID+") import (.+)"),IMPORT=Pattern.compile("import ("+ID+")(?: as ("+ID+"))?"),NAME=Pattern.compile("("+ID+")(?: as ("+ID+"))?"),CALL=Pattern.compile("(?:"+ID+"\\s*=\\s*)?("+ID+"(?:\\."+ID+")?)\\s*\\((.*)\\)"),ASSIGN=Pattern.compile("("+ID+")\\s*=");
 static boolean request(String t){
  return Arrays.asList("sprawdz wplyw poprawki na inne pliki","czy poprawka zepsuje inne pliki","sprawdz czy ta poprawka zepsuje inne pliki","sprawdz zaleznosci przed zapisem","sprawdz zgodnosc poprawki z wywolaniami").contains(NaturalChat.fold(t).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));
 }
 static boolean module(String p){return p!=null&&MOD.matcher(p).matches();}
 static List<PythonCallAudit064.Row> rows(String s){
  if(!"ok".equals(PythonLexical063.scan(s).status)||s.contains("\"\"\"")||s.contains("'''")||s.contains("\\\n")||s.contains("\\\r")||s.contains("\ufeff"))return null;
  return PythonCallAudit064.logical(s);
 }
 static class Sig{
  final List<String> params=new ArrayList<>();final Set<String> optional=new HashSet<>();
  public boolean equals(Object other){if(!(other instanceof Sig))return false;Sig s=(Sig)other;return params.equals(s.params)&&optional.equals(s.optional);}
  public int hashCode(){return Objects.hash(params,optional);}
 }
 static Map<String,Sig> signatures(List<PythonCallAudit064.Row> seq){
  Map<String,Sig> out=new HashMap<>();boolean decor=false;
  for(PythonCallAudit064.Row row:seq){
   String t=row.text;if(t.startsWith("@")){decor=true;continue;}
   Matcher m=PythonCallAudit064.DEF.matcher(t);
   if(m.matches()&&!decor){
    List<String> fields=PythonCallAudit064.split(m.group(2));Sig s=new Sig();boolean valid=fields!=null;
    if(valid)for(String x:fields){
     Matcher p=PythonCallAudit064.PARAM.matcher(x);
     if(!p.matches()||s.params.contains(p.group(1))||(!s.optional.isEmpty()&&p.group(2)==null)||Pattern.compile("\\blambda\\b").matcher(x).find()){valid=false;break;}
     s.params.add(p.group(1));if(p.group(2)!=null)s.optional.add(p.group(1));
    }
    if(valid){if(!out.containsKey(m.group(1)))out.put(m.group(1),s);else out.put(m.group(1),null);}
   }decor=false;
  }
  out.values().removeAll(Collections.singleton(null));return out;
 }
 static Boolean accepts(Sig s,List<String> args){
  if(args==null)return null;
  Set<String> used=new HashSet<>();int pos=0;boolean keyword=false;
  for(String x:args){
   if(x.startsWith("*")||PythonCallAudit064.complex(x))return null;
   Matcher m=PythonCallAudit064.KEY.matcher(x);
   if(m.matches()){keyword=true;String n=m.group(1);if(!s.params.contains(n)||used.contains(n))return false;used.add(n);}
   else{if(keyword)return null;if(pos>=s.params.size())return false;used.add(s.params.get(pos++));}
  }
  Set<String> missing=new HashSet<>(s.params);missing.removeAll(used);missing.removeAll(s.optional);return missing.isEmpty();
 }
 static String inspect(String module,String old,String replacement,Map<String,String> callers,boolean partial)throws IOException{
  List<PythonCallAudit064.Row> a=rows(old),b=rows(replacement);if(a==null||b==null)throw new IOException(BAD);
  Map<String,Sig> before=signatures(a),after=signatures(b);Set<String> changed=new HashSet<>();
  for(String n:before.keySet())if(!before.get(n).equals(after.get(n)))changed.add(n);
  List<String> issues=new ArrayList<>();int checked=0;
  for(Map.Entry<String,String> entry:callers.entrySet()){
   String path=entry.getKey();List<PythonCallAudit064.Row> seq=rows(entry.getValue());if(seq==null){partial=true;continue;}
   Map<String,String> aliases=new HashMap<>();
   for(PythonCallAudit064.Row row:seq){
    String t=row.text;Matcher m=FROM.matcher(t);
    if(m.matches()&&m.group(1).equals(module)){
     List<String> items=PythonCallAudit064.split(m.group(2));
     if(items==null){partial=true;continue;}
     for(String x:items){
      Matcher nam=NAME.matcher(x);if(!nam.matches()){partial=true;continue;}
      String n=nam.group(1),alias=nam.group(2)==null?n:nam.group(2);aliases.put(alias,n);
      if(changed.contains(n)&&!after.containsKey(n))issues.add(path+":"+row.line+" — import "+n+": brak tej samej jawnej sygnatury w propozycji.");
     }continue;
    }
    m=IMPORT.matcher(t);if(m.matches()&&m.group(1).equals(module)){aliases.put(m.group(2)==null?module:m.group(2),null);continue;}
    Matcher call=CALL.matcher(t);
    if(call.matches()){
     String token=call.group(1);int dot=token.indexOf('.');String head=dot<0?token:token.substring(0,dot),tail=dot<0?"":token.substring(dot+1),n=aliases.get(head);
     if(!tail.isEmpty())n=aliases.containsKey(head)&&n==null?tail:null;
     if(changed.contains(n)){
      if(!after.containsKey(n)){checked++;if(!tail.isEmpty())issues.add(path+":"+row.line+" — "+n+": brak tej samej jawnej sygnatury w propozycji.");}
      else{
       List<String> args=PythonCallAudit064.split(call.group(2));Boolean x=accepts(before.get(n),args),y=accepts(after.get(n),args);
       if(x==null||y==null)partial=true;
       else{checked++;if(x&&!y)issues.add(path+":"+row.line+" — "+n+": wywołanie pasowało przed, nie pasuje po.");}
      }
     }
     Matcher ass=ASSIGN.matcher(t);if(ass.lookingAt())aliases.remove(ass.group(1));continue;
    }
    if(!aliases.isEmpty()){partial=true;aliases.clear();}
   }
  }
  StringBuilder out=new StringBuilder("Wpływ poprawki "+module+".py: zmienione jawne sygnatury "+changed.size()+"; sprawdzone wywołania "+checked+"; kandydaci na regresje "+issues.size()+".");
  for(int i=0;i<Math.min(10,issues.size());i++)out.append("\n").append(issues.get(i));
  if(!issues.isEmpty())out.append("\nNie zalecam zapisu bez sprawdzenia tych zależności.");
  if(partial||issues.size()>10)out.append("\nZakres niepełny: pominięte nieobsługiwane konstrukcje lub limit.");
  return out.append("\nTo kontrola jawnych importów i prostych wywołań na poziomie modułu; nie dowód działania, nie analizuje wnętrza funkcji ani importów dynamicznych. Nie uruchomiłem kodu i nie zapisałem poprawki.").toString();
 }
}
