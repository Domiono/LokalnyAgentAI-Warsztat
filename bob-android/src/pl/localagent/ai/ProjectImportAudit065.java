package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class ProjectImportAudit065{
 static final String BAD="Nie mam pełnego spisu lub odczytu projektu. Nie potwierdzam brakujących modułów.",STALE="Projekt zmienił się podczas kontroli. Powtórz audyt importów.";
 static boolean request(String t){return Arrays.asList("sprawdz brakujace lokalne importy python","sprawdz importy calego projektu python","znajdz brakujace moduly w projekcie python").contains(ChatProtocol.folded(t).trim().replaceFirst("[ .?!]+$",""));}
 static String[] result(String k,String target){return new String[]{k,target};}
 static String[] resolve(Set<String> paths,String path,String mod){
  String folder=PythonImports052.parent(path),part=mod.replaceFirst("^\\.+","").replace('.','/');List<String>bases=new ArrayList<>();
  if(mod.startsWith(".")){
   int dots=0;while(dots<mod.length()&&mod.charAt(dots)=='.')dots++;
   String base=folder;for(int i=0;i<dots;i++){if(base.isEmpty()||!paths.contains(base+"/__init__.py"))return result("unknown",null);if(i+1<dots)base=PythonImports052.parent(base);}bases.add(base);
  }else{
   String top=part.split("/")[0];for(String b:Arrays.asList("","src"))if(paths.contains((b.isEmpty()?"":b+"/")+top+"/__init__.py"))bases.add(b);
   if(bases.size()>1)return result("ambiguous",null);
   if(bases.isEmpty()){
    Set<String> c=new LinkedHashSet<>(PythonImports052.options(path,mod));c.add("src/"+part+".py");c.add("src/"+part+"/__init__.py");c.retainAll(paths);
    return c.size()==1?result("found",c.iterator().next()):result(c.isEmpty()?"unknown":"ambiguous",null);
   }
   if(paths.contains(top+".py")||paths.contains("src/"+top+".py"))return result("ambiguous",null);
  }
  String base=(bases.get(0).isEmpty()?"":bases.get(0)+"/")+part;boolean f=paths.contains(base+".py"),d=paths.contains(base+"/__init__.py");
  if(f&&d)return result("ambiguous",null);if(f||d)return result("found",base);
  for(String p:paths)if(p.startsWith(base+"/")||p.startsWith(base+"."))return result("unknown",null);
  return result("missing",base);
 }
 static String inspect(Set<String>paths,Map<String,String>sources)throws Exception{
  Map<String,Integer> counts=new HashMap<>();List<String> issues=new ArrayList<>();for(String k:Arrays.asList("found","missing","unknown","ambiguous","limited"))counts.put(k,0);
  for(Map.Entry<String,String> entry:new TreeMap<>(sources).entrySet()){
   if(entry.getValue().replace("\r\n","\n").replace("\r","\n").contains(String.valueOf((char)92)+"\n")){counts.merge("limited",1,Integer::sum);continue;}
   String p=entry.getKey();List<String> lines=DiagnosisEvidence065.masked(entry.getValue().replace("\r\n","\n").replace("\r","\n").split("\n",-1),".py");int i=0;
   for(String line:lines){if(++i>5000){counts.merge("limited",1,Integer::sum);break;}Matcher m=PythonImports052.IMPORT.matcher(line);if(!m.matches())m=PythonImports052.FROM.matcher(line);
    if(!m.matches()){if(line.trim().startsWith("import ")||line.trim().startsWith("from ")||line.contains("import_module("))counts.merge("limited",1,Integer::sum);continue;}
    String mod=m.group(1);if(!Dependencies055.visible(mod)){counts.merge("limited",1,Integer::sum);continue;}
    String[] r=resolve(paths,p,mod);counts.merge(r[0],1,Integer::sum);
    if(r[0].equals("missing")&&issues.size()<12)issues.add(ProjectAudit052.label(p)+":"+i+" — brak "+ProjectAudit052.label(r[1])+".py lub "+ProjectAudit052.label(r[1])+"/__init__.py w widocznym pakiecie.");
   }
  }
  return "Audyt importów lokalnych Python: "+sources.size()+" plików. Powiązane "+counts.get("found")+", braki w widocznym pakiecie: "+counts.get("missing")+", niepotwierdzone zewnętrzne lub inne: "+counts.get("unknown")+", niejednoznaczne: "+counts.get("ambiguous")+", pominięte deklaracje: "+counts.get("limited")+".\n"+String.join("\n",issues)+"\nTylko proste importy najwyższego poziomu z widocznych pakietów lub układu src. Nie sprawdzałem instalacji bibliotek, symboli ani wykonania. Nie zmieniłem projektu.";
 }
}
