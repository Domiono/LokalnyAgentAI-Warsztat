package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class PythonLocalImport064{
 static final String BAD="Nie przygotowałem poprawki. Potrzebuję jednego jawnego lokalnego importu i dokładnie jednego pliku zastępczego z odpowiadającymi nazwami.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,63}";
 static final Pattern IMPORT=Pattern.compile("from ("+ID+") import ("+ID+"(?: *, *"+ID+"){0,7})( *#.*)?"),DECL=Pattern.compile("(?:def|class) ("+ID+")\\s*(?:\\(.*\\))?\\s*:");
 static String[] request(String t){Matcher m=Pattern.compile("(?iu)(?:napraw|przygotuj poprawkę|przygotuj poprawke)\\s+(?:brakujący|brakujacy) lokalny import ("+ID+") w (?:pliku )?("+ID+"\\.py)[?!]?").matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static void check(String s)throws Exception{need(s.getBytes(java.nio.charset.StandardCharsets.UTF_8).length<=80000&&!s.replace("\r\n","").contains("\r")&&PythonLexical063.scan(s).status.equals("ok")&&!s.contains("\"\"\"")&&!s.contains("'''")&&!s.contains("\\\n")&&!s.contains("\\\r")&&!s.contains("\ufeff"));for(String l:s.split("\\R",-1))need(ProjectReadPolicy.scrub(l).equals(l));}
 static class Result{String original,next,answer;Result(String a,String b,String c){original=a;next=b;answer=c;}}
 static Result prepare(String[] cmd,PythonStartup062.Read read,PythonStartup062.Exists exists,List<String> files,boolean limited)throws Exception{
  String old=cmd[0],entry=cmd[1];need(!limited&&Dependencies055.visible(old)&&!PythonStartup062.STD.contains(old)&&!Arrays.asList("PIL","yaml","cv2","bs4","sklearn").contains(old)&&!exists.exists(old+".py")&&!exists.exists(old+"/__init__.py"));
  if(exists.exists("requirements.txt"))for(String raw:read.read("requirements.txt").split("\\R",-1)){
   String l=raw.trim();if(l.isEmpty()||l.startsWith("#"))continue;Matcher m=Dependencies055.PY_SPEC.matcher(l);need(m.matches()&&!m.group(1).toLowerCase(Locale.ROOT).replace('-','_').equals(old.toLowerCase(Locale.ROOT)));}
  String source=read.read(entry);check(source);String[] lines=source.split("(?<=\\n)",-1);int match=-1;List<String> names=null;int start=-1,end=-1;
  for(int i=0;i<lines.length;i++){
   String line=lines[i].replaceAll("[\\r\\n]+$","");Matcher m=IMPORT.matcher(line);
   if(m.matches()&&m.group(1).equals(old)){need(match<0);match=i;start=m.start(1);end=m.end(1);names=Arrays.asList(m.group(2).split(" *, *"));}
   else if(Pattern.compile("^\\s*(?:from|import)\\s+"+Pattern.quote(old)+"(?:\\b|\\.)").matcher(line).find())throw new IOException(BAD);
  }
  need(match>=0&&names!=null&&new HashSet<>(names).size()==names.size());
  int loc=match+1;need(PythonCallAudit064.logical(source).stream().anyMatch(x->x.line==loc&&x.text.startsWith("from "+old+" import ")));
  List<String> root=new ArrayList<>();for(String p:files){need(!p.startsWith(old+"/"));if(p.matches(ID+"\\.py")&&!p.equals(entry))root.add(p);}need(root.size()<=24&&new HashSet<>(root).size()==root.size());
  Collections.sort(root);String candidate=null,snapshot=null;
  for(String p:root){String body=read.read(p);check(body);Set<String> declared=new HashSet<>();boolean decorated=false;
   for(PythonCallAudit064.Row row:PythonCallAudit064.logical(body)){
    if(row.text.startsWith("@")){decorated=true;continue;}
    Matcher m=DECL.matcher(row.text);if(m.matches()&&!decorated)declared.add(m.group(1));decorated=false;
   }
   if(declared.containsAll(names)){need(candidate==null);candidate=p;snapshot=body;}
  }
  need(candidate!=null&&snapshot.equals(read.read(candidate))&&source.equals(read.read(entry)));String next=candidate.substring(0,candidate.length()-3);for(String p:files)need(!p.startsWith(next+"/"));
  String line=lines[match];lines[match]=line.substring(0,start)+next+line.substring(end);String result=String.join("",lines);check(result);
  return new Result(source,result,"Znalazłem jeden lokalny plik "+candidate+" z definicjami: "+String.join(", ",names)+". Proponuję zastąpić import "+old+" importem "+next+" w wierszu "+(match+1)+". To kandydat na naprawę, nie dowód zgodności działania. Sprawdź propozycję i zatwierdź zapis; kodu nie uruchomiłem.");
 }
}
