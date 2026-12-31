package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class PackageImportRepair066{
 static final String STALE="Projekt, import albo pliki zastępcze zmieniły się podczas diagnozy. Ponów polecenie.",HOLD="Potwierdziłem brak lokalnego modułu, ale nie znalazłem jednej bezpiecznej zamiany. Nie zmieniłem projektu.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,63}";
 static final Pattern DECL=Pattern.compile("from (\\.*"+ID+"(?:\\."+ID+")*) import ("+ID+"(?: as "+ID+")?(?: *, *"+ID+"(?: as "+ID+")?){0,7})( *#.*)?");
 static boolean request(String text){String t=NaturalChat.fold(text);return text.length()<=300&&Pattern.compile("\\b(?:importu?|modulu?|modulow|modulenotfounderror|importerror)\\b").matcher(t).find()&&Pattern.compile("\\b(?:napraw|popraw|ogarnij|zaradz|usun blad)\\b").matcher(t).find();}
 static class Match{String p,old,base,names;int line,start,end;Match(String p,int i,Matcher m,String b){this.p=p;line=i;old=m.group(1);names=m.group(2);start=m.start(1);end=m.end(1);base=b;}}
 static class Result{final String answer,path,next,marker;Result(String a,String p,String n,String m){answer=a;path=p;next=n;marker=m;}}
 static Result hold(){return new Result(HOLD,null,null,null);}
 static Result scan(Set<String> paths,Map<String,String> sources,String project)throws Exception{
  List<Match> missing=new ArrayList<>();
  for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
   String p=e.getKey(),s=e.getValue();String[] raw=s.replace("\r\n","\n").replace("\r","\n").split("\n",-1);
   List<String> clean=DiagnosisEvidence065.masked(raw,".py");
   for(int i=0;i<raw.length;i++){Matcher m=DECL.matcher(raw[i]);if(!m.matches()||!clean.get(i).trim().startsWith("from ")||!m.group(1).contains("."))continue;
    String[] r=ProjectImportAudit065.resolve(paths,p,m.group(1));if(r[0].equals("missing"))missing.add(new Match(p,i,m,r[1]));
   }
  }
  if(missing.isEmpty())return null;if(missing.size()!=1)return hold();
  Match target=missing.get(0);String source=sources.get(target.p),parent=PythonImports052.parent(target.base),init=parent+"/__init__.py";
  if(parent.isEmpty()||!sources.containsKey(init))return hold();
  String packageSource=sources.get(init);if(packageSource.contains("__path__")||packageSource.contains("__getattr__")||packageSource.contains("extend_path"))return hold();
  try{
   PythonLocalImport064.check(source);Set<String> names=new TreeSet<>();for(String n:target.names.split(" *, *"))if(!names.add(n.trim().split(" as ")[0]))return hold();
   int mentions=0;boolean actual=false;
   for(PythonCallAudit064.Row row:PythonCallAudit064.logical(source)){if(row.text.startsWith("from "+target.old+" import ")){mentions++;if(row.line==target.line+1)actual=true;}}
   if(mentions!=1||!actual)return hold();
   String[] lines=source.split("(?<=\\n)",-1);String nextPath=null;
   for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
    String p=e.getKey();if(p.equals(target.p)||p.equals(init)||!PythonImports052.parent(p).equals(parent)||!p.substring(p.lastIndexOf('/')+1).matches(ID+"\\.py"))continue;
    String body=e.getValue();PythonLocalImport064.check(body);Set<String> found=new HashSet<>();boolean decorated=false;
    for(PythonCallAudit064.Row row:PythonCallAudit064.logical(body)){
     if(row.text.startsWith("@")){decorated=true;continue;}
     Matcher d=PythonLocalImport064.DECL.matcher(row.text);if(d.matches()&&names.contains(d.group(1))){if(decorated||!found.add(d.group(1)))return hold();}
     else {Set<String> terms=DiagnosisEvidence065.tokens(row.text);for(String n:names)if(terms.contains(n.toLowerCase(Locale.ROOT)))return hold();}
     decorated=false;
    }
    if(found.equals(names)){if(nextPath!=null)return hold();for(String path:paths)if(path.startsWith(p.substring(0,p.length()-3)+"/"))return hold();nextPath=p;}
   }
   if(nextPath==null)return hold();
   String nextModule=target.old.substring(0,target.old.lastIndexOf('.')+1)+nextPath.substring(nextPath.lastIndexOf('/')+1,nextPath.length()-3);
   String line=lines[target.line];lines[target.line]=line.substring(0,target.start)+nextModule+line.substring(target.end);
   String next=String.join("",lines);PythonLocalImport064.check(next);
   JSONObject marks=new JSONObject();for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())marks.put(e.getKey(),ExampleMemory059.digest(e.getValue()));
   String marker=new JSONObject().put("project",project).put("inventory",ExampleMemory059.digest(new JSONArray(new TreeSet<>(paths)).toString())).put("files",marks).put("path",target.p).put("new",ExampleMemory059.digest(next)).put("replacement",nextPath).toString();
   return new Result("Znalazłem brak lokalnego modułu w "+ProjectAudit052.label(target.p)+":"+(target.line+1)+". Jedyny plik w tym pakiecie z wymaganymi definicjami to "+ProjectAudit052.label(nextPath)+". Przygotowałem zmianę importu "+target.old+" → "+nextModule+" z zachowaniem nazw i aliasów. Kontrola leksykalna Android; nie uruchomiłem projektu ani nie potwierdziłem zachowania. Zatwierdź zapis.",target.p,next,marker);
  }catch(Exception e){return hold();}
 }
}
