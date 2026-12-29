package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Narrow top-level import scan; never execute Python or import packages. */
final class PythonImports052{
 interface Exists{boolean file(String path)throws Exception;}
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+importy\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.py)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static final String MOD="[A-Za-z_]\\w*(?:\\.[A-Za-z_]\\w*)*";
 static final Pattern IMPORT=Pattern.compile("^import\\s+("+MOD+")(?:\\s+as\\s+[A-Za-z_]\\w*)?\\s*(?:#.*)?$");
 static final Pattern FROM=Pattern.compile("^from\\s+(\\.*"+MOD+")\\s+import\\s+(?:[A-Za-z_]\\w*|\\*)(?:\\s+as\\s+[A-Za-z_]\\w*)?\\s*(?:#.*)?$");
 static String parent(String p){int i=p.lastIndexOf('/');return i<0?"":p.substring(0,i);}
 static List<String> options(String path,String module){
  String folder=parent(path),part=module;Set<String> bases=new LinkedHashSet<>();
  if(module.startsWith(".")){int dots=0;while(dots<module.length()&&module.charAt(dots)=='.')dots++;part=module.substring(dots);String base=folder;for(int i=1;i<dots;i++){if(base.isEmpty())return Collections.emptyList();base=parent(base);}bases.add(base);}
  else{bases.add("");bases.add(folder);}
  String rel=part.replace('.','/');List<String> r=new ArrayList<>();for(String b:bases){String pre=b.isEmpty()?"":b+"/";r.add(pre+rel+".py");r.add(pre+rel+"/__init__.py");}return r;
 }
 static String report(String source,String path,Exists exists){
  boolean limited=source.contains("\"\"\"")||source.contains("'''");List<String> rows=new ArrayList<>();int total=0,found=0;
  if(!limited){String[] lines=source.split("\\r?\\n",-1);for(int i=0;i<lines.length;i++){
   if(i>=3000||total>=40){limited=true;break;}
   Matcher m=IMPORT.matcher(lines[i]);if(!m.matches()){m=FROM.matcher(lines[i]);if(!m.matches())continue;}
   String module=m.group(1),local=null;total++;
   for(String p:options(path,module))try{if(exists.file(p)){local=p;break;}}catch(Exception ignored){}
   if(local!=null)found++;
   if(rows.size()<12)rows.add("• wiersz "+(i+1)+": "+module+" — "+(local==null?"nie potwierdzono lokalnego pliku":"lokalny kandydat: "+local));
  }}
  String out="Jawne importy Python: "+total+"; lokalne kandydaty "+found+"; niepotwierdzone "+(total-found)+".";
  if(!rows.isEmpty())out+="\n"+String.join("\n",rows);if(limited||total>12)out+="\nKontrola ograniczona.";
  return out+"\nTo proste importy najwyższego poziomu, nie pełne rozwiązywanie pakietów. Brak pliku nie oznacza braku biblioteki. Nie importowałem kodu ani nie zmieniłem projektu.";
 }
}
