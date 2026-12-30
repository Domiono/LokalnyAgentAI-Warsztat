package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Find repeated top-level GDScript function names; no execution. */
final class DuplicateFunc055 {
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|znajdź|znajdz)\\s+(?:powtórzone|powtorzone|zduplikowane)\\s+funkcje\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.gd)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String report(String source){
  if(source.length()>80000||(source.contains("-----BEGIN ")&&source.contains("PRIVATE KEY-----")))throw new IllegalArgumentException("limit");
  if(source.startsWith("\ufeff"))source=source.substring(1);
  Map<String,List<Integer>> names=new LinkedHashMap<>();String state="";String[] lines=source.split("\\r\\n|\\r|\\n",-1);
  Pattern pattern=Pattern.compile("^(?:static[ \\t]+)?func[ \\t]+([A-Za-z_][A-Za-z0-9_]{0,79})[ \\t]*\\(");
  for(int n=0;n<lines.length;n++){
   if(n>=5000)throw new IllegalArgumentException("limit");String line=lines[n];
   if(state.isEmpty()){Matcher m=pattern.matcher(line);if(m.find())names.computeIfAbsent(m.group(1),k->new ArrayList<>()).add(n+1);}
   for(int i=0;i<line.length();){char c=line.charAt(i);
    if(!state.isEmpty()){if(c=='\\'){i+=2;continue;}if(line.startsWith(state,i)){i+=state.length();state="";continue;}i++;continue;}
    if(c=='#')break;if(c=='"'||c=='\''){String one=String.valueOf(c);String three=one+one+one;state=line.startsWith(three,i)?three:one;i+=state.length();continue;}i++;
   }
   if(state.length()==1)throw new IllegalArgumentException("literal");
  }
  if(!state.isEmpty())throw new IllegalArgumentException("literal");
  int count=0,dupes=0;StringBuilder rows=new StringBuilder();
  for(Map.Entry<String,List<Integer>> e:names.entrySet()){List<Integer> hits=e.getValue();count+=hits.size();if(hits.size()<2)continue;if(++dupes>12)continue;String name=e.getKey();
   if(!ProjectReadPolicy.scrub(name).equals(name)||Pattern.compile("(?i)secret|token|password|credential|private_key").matcher(name).find())name="[ukryta nazwa]";
   rows.append("\n• ").append(name).append(" — wiersze ");for(int i=0;i<Math.min(12,hits.size());i++){if(i>0)rows.append(", ");rows.append(hits.get(i));}if(hits.size()>12)rows.append(" i dalsze");
  }
  return "Powtórzone nazwy funkcji najwyższego poziomu: "+dupes+". Rozpoznane deklaracje: "+count+"."+rows+(dupes>12?"\nLista skrócona do 12 nazw.":"")+"\nTo tekstowe wykrywanie kandydatów; pomijam metody klas wewnętrznych. Nie uruchamiałem Godot ani nie zmieniałem pliku.";
 }
}
