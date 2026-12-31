package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.*;
final class RequirementsRepair062{
 static final String BAD="Nie przygotowałem zmiany. Wymagam prostego istniejącego requirements.txt i rozpoznanej brakującej deklaracji pakietu; niczego nie instaluję.";
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:przygotuj|zaproponuj)\\s+(?:poprawkę|poprawke)\\s+requirements\\.txt\\s+dla\\s+([A-Za-z0-9_./-]{1,140}\\.py)[?!]?").matcher(t.trim());return m.matches()?m.group(1):null;}
 static String known(String v){switch(v){case "PIL":return "Pillow";case "yaml":return "PyYAML";case "bs4":return "beautifulsoup4";case "sklearn":return "scikit-learn";default:return null;}}
 static class Result{String original,next;List<String> extra;Result(String a,String b,List<String> c){original=a;next=b;extra=c;}String answer(){return "Przygotowałem dopisanie do requirements.txt: "+String.join(", ",extra)+". Tylko znane mapowania importów; bez ustalania wersji i instalacji. Sprawdź propozycję i zatwierdź zapis. Nieznanych nazw ani istniejących wpisów nie zmieniam.";}}
 static Result candidate(String s,Set<String> unknown)throws Exception{
  if(s.contains("\ufeff")||s.replace("\r\n","").contains("\r")||s.contains("\r\n")&&s.replace("\r\n","").contains("\n"))throw new IOException(BAD);
  Set<String> seen=new HashSet<>();for(String raw:s.split("\\R",-1)){if(!ProjectReadPolicy.scrub(raw).equals(raw))throw new IOException(BAD);String l=raw.trim();if(l.isEmpty()||l.startsWith("#"))continue;Matcher m=Dependencies055.PY_SPEC.matcher(l);if(!m.matches()||!Dependencies055.visible(m.group(1)))throw new IOException(BAD);seen.add(PythonStartup062.norm(m.group(1)));}
  Set<String> extra=new TreeSet<>();for(String v:unknown){String p=known(v);if(p!=null&&!seen.contains(PythonStartup062.norm(p)))extra.add(p);}
  if(extra.isEmpty())throw new IOException(BAD);
  String nl=s.contains("\r\n")?"\r\n":"\n";
  return new Result(s,s+(!s.isEmpty()&&!s.endsWith(nl)?nl:"")+String.join(nl,extra)+nl,new ArrayList<>(extra));
 }
 static Result prepare(String entry,PythonStartup062.Read read,PythonStartup062.Exists exists)throws Exception{
  String original=read.read("requirements.txt");Set<String> unknown=new TreeSet<>();PythonStartup062.run(entry,read,exists,unknown);Result r=candidate(original,unknown);
  if(!original.equals(read.read("requirements.txt")))throw new IOException(BAD);return r;
 }
}
