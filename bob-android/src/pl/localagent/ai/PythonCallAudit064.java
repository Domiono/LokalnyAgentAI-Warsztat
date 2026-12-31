package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class PythonCallAudit064{
 static final String BAD="Nie potwierdziłem odczytu pliku Python.",ID="[A-Za-z_][A-Za-z0-9_]{0,63}";
 static final Pattern DEF=Pattern.compile("def ("+ID+")\\s*\\((.*)\\)\\s*:"),DEFNAME=Pattern.compile("def ("+ID+")"),CALL=Pattern.compile("(?:(("+ID+"))\\s*=\\s*)?("+ID+")\\s*\\((.*)\\)"),PARAM=Pattern.compile("("+ID+")(?:\\s*=\\s*(.+))?"),KEY=Pattern.compile("("+ID+")\\s*=(?!=)\\s*(.+)"),ASSIGN=Pattern.compile("("+ID+")\\s*(?::[^=]+)?(?:=|\\+=|-=|\\*=|/=)");
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|znajdź|znajdz)\\s+(?:argumenty wywołań funkcji|argumenty wywolan funkcji|błędy argumentów|bledy argumentow)\\s+w\\s+pliku\\s+(?:Python\\s+)?([A-Za-z0-9_./-]{1,140}\\.py)[?!]?").matcher(t.trim());return m.matches()?m.group(1):null;}
 static List<String> split(String s){
  char quote=0;boolean escape=false;int depth=0,start=0;List<String> out=new ArrayList<>();
  for(int i=0;i<s.length();i++){char c=s.charAt(i);
   if(quote!=0){if(escape)escape=false;else if(c=='\\')escape=true;else if(c==quote)quote=0;continue;}
   if(c=='\''||c=='"')quote=c;else if("([{".indexOf(c)>=0)depth++;else if(")]}".indexOf(c)>=0){if(--depth<0)return null;}
   else if(c==','&&depth==0){out.add(s.substring(start,i).trim());start=i+1;}
  }
  if(quote!=0||depth!=0)return null;String tail=s.substring(start).trim();if(!tail.isEmpty())out.add(tail);if(out.size()>24||out.contains(""))return null;return out;
 }
 static class Row{int line;String text;Row(int l,String t){line=l;text=t;}}
 static List<Row> logical(String s){
  List<Row> result=new ArrayList<>();String[] lines=s.replace("\r\n","\n").replace("\r","\n").split("\n",-1);
  List<String> pieces=new ArrayList<>();int depth=0,first=0;boolean top=false;
  for(int no=0;no<lines.length;no++){
   String line=lines[no];if(pieces.isEmpty()){first=no+1;top=!line.isEmpty()&&!Character.isWhitespace(line.charAt(0));}
   char quote=0;boolean escape=false;int end=line.length();
   for(int i=0;i<line.length();i++){char c=line.charAt(i);if(quote!=0){if(escape)escape=false;else if(c=='\\')escape=true;else if(c==quote)quote=0;}
    else if(c=='\''||c=='"')quote=c;else if(c=='#'){end=i;break;}else if("([{".indexOf(c)>=0)depth++;else if(")]}".indexOf(c)>=0)depth--;
   }
   String p=line.substring(0,end).trim();pieces.add(p);
   if(depth==0){StringJoiner out=new StringJoiner(" ");for(String v:pieces)if(!v.isEmpty())out.add(v);String t=out.toString();if(top&&!t.isEmpty())result.add(new Row(first,t));pieces.clear();}
  }return result;
 }
 static class Sig{List<String> params=new ArrayList<>();Set<String> optional=new HashSet<>();}
 static boolean complex(String s){return Pattern.compile("\\blambda\\b|\\bfor\\b").matcher(s).find();}
 static String analyze(String s){
  if(s==null||!PythonLexical063.scan(s).status.equals("ok")||s.contains("\"\"\"")||s.contains("'''")||s.contains("\\\n")||s.contains("\\\r"))return "Kontrola argumentów niepełna: złożone napisy, składnia lub limit odczytu. Nie uruchomiłem kodu.";
  Map<String,Sig> signatures=new HashMap<>();boolean decorated=false,partial=false;int checked=0;List<String> issues=new ArrayList<>();
  for(Row row:logical(s)){
   String text=row.text;
   if(text.startsWith("@")){decorated=true;partial=true;continue;}
   if(text.startsWith("def ")){
    Matcher m=DEF.matcher(text),name=DEFNAME.matcher(text);if(name.find())signatures.remove(name.group(1));boolean matched=m.matches();
    List<String> fields=matched?split(m.group(2)):null;Sig sig=new Sig();boolean valid=!decorated&&fields!=null;
    if(valid)for(String x:fields){Matcher p=PARAM.matcher(x);if(!p.matches()||sig.params.contains(p.group(1))||(!sig.optional.isEmpty()&&p.group(2)==null)||Pattern.compile("\\blambda\\b").matcher(x).find()){valid=false;break;}sig.params.add(p.group(1));if(p.group(2)!=null)sig.optional.add(p.group(1));}
    if(valid&&signatures.size()<60)signatures.put(m.group(1),sig);else partial=true;decorated=false;continue;
   }
   decorated=false;Matcher m=CALL.matcher(text);boolean isCall=m.matches();
   if(isCall&&signatures.containsKey(m.group(3))){
    if(checked>=100){partial=true;break;}
    List<String> args=split(m.group(4));Sig sig=signatures.get(m.group(3));boolean valid=args!=null;
    if(valid)for(String x:args)if(x.startsWith("*")||complex(x)){valid=false;break;}
    if(!valid)partial=true;
    else{
     Set<String> used=new HashSet<>();List<String> problems=new ArrayList<>();int pos=0;boolean keyword=false;
     for(String x:args){Matcher k=KEY.matcher(x);if(k.matches()){keyword=true;String n=k.group(1);if(!sig.params.contains(n))problems.add("nieznany argument "+n);else if(used.contains(n))problems.add("powtórzony argument "+n);used.add(n);}
      else{if(keyword){valid=false;break;}if(pos>=sig.params.size()){if(!problems.contains("za dużo argumentów pozycyjnych"))problems.add("za dużo argumentów pozycyjnych");}
       else used.add(sig.params.get(pos++));}}
     if(valid){checked++;List<String> missing=new ArrayList<>();for(String p:sig.params)if(!used.contains(p)&&!sig.optional.contains(p))missing.add(p);if(!missing.isEmpty())problems.add("brakuje: "+String.join(", ",missing));
      if(!problems.isEmpty())issues.add("wiersz "+row.line+", "+m.group(3)+": "+String.join("; ",problems)+".");}else partial=true;
    }
   }else if(text.startsWith("import ")||text.startsWith("from ")||text.startsWith("del ")||text.startsWith("class ")||text.startsWith("async def ")||text.startsWith("exec(")){signatures.clear();partial=true;}
   else if(isCall||!ASSIGN.matcher(text).find())partial=true;
   Matcher ass=ASSIGN.matcher(text);if(ass.lookingAt()&&signatures.containsKey(ass.group(1))){signatures.remove(ass.group(1));partial=true;}
  }
  StringBuilder out=new StringBuilder("Kontrola argumentów Python: sprawdzone wywołania "+checked+"; kandydaci na błędy "+issues.size()+".");
  for(int i=0;i<Math.min(10,issues.size());i++)out.append("\n"+issues.get(i));if(issues.isEmpty())out.append("\nNie wykryłem problemu w sprawdzonych wywołaniach.");
  if(partial||issues.size()>10)out.append("\nZakres niepełny: pominięte nieobsługiwane definicje, wywołania, przesłonięcia lub limity.");
  return out.append("\nTo statyczne sprawdzenie prostych wywołań na poziomie modułu, nie pełny parser, analiza wnętrza funkcji ani test wykonania. Nie uruchomiłem kodu i nie zmieniłem pliku.").toString();
 }
}
