package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.*;
final class ImportCycles057{
 static final String NAME="[A-Za-z_][A-Za-z0-9_]*";
 static final Pattern FILE=Pattern.compile("("+NAME+")\\.py"),IMP=Pattern.compile("import\\s+("+NAME+")(?:\\s+as\\s+"+NAME+")?\\s*(?:#.*)?$"),FROM=Pattern.compile("from\\s+("+NAME+")\\s+import\\s+[^#]+(?:#.*)?$");
 static boolean requested(String text){return Arrays.asList("sprawdz cykle importow python","znajdz cykle importow python","sprawdz zapetlone importy python").contains(NaturalChat.fold(text).replaceAll("(?<![ ?!.])[ ?!.]+$",""));}
 static class Scan{Set<String> names=new TreeSet<>();boolean partial;}
 static Scan imports(String text)throws Exception{
  String[] lines=text.split("\\r\\n|\\n|\\r");if(lines.length>5000)throw new IOException("limit");Scan result=new Scan();String doc=null;
  for(String l:lines){if(doc!=null){if(l.contains(doc)){if(!l.trim().equals(doc))throw new IOException("multiline");doc=null;}continue;}
   if(l.contains("\"\"\"")||l.contains("'''")){String s=l.trim(),q=s.startsWith("\"\"\"")?"\"\"\"":s.startsWith("'''")?"'''":null;if(q!=null&&s.equals(q)){doc=q;continue;}if(q!=null&&s.endsWith(q)&&s.length()>=6&&s.indexOf(q,3)==s.length()-3)continue;throw new IOException("multiline");}
   if(l.startsWith("import ")||l.startsWith("from ")){Matcher m=IMP.matcher(l);if(!m.matches())m=FROM.matcher(l);if(m.matches())result.names.add(m.group(1));else result.partial=true;}
  }if(doc!=null)throw new IOException("multiline");return result;
 }
 static String report(Map<String,Set<String>> graph,boolean partial,int skipped){
  List<String> valid=new ArrayList<>(graph.keySet());Collections.sort(valid);Map<String,Set<String>> reach=new HashMap<>();int edges=0;
  for(String n:valid){Set<String> a=new TreeSet<>(graph.get(n));a.retainAll(valid);edges+=a.size();reach.put(n,a);}
  for(String k:valid)for(String n:valid)if(reach.get(n).contains(k))reach.get(n).addAll(reach.get(k));
  Set<String> seen=new HashSet<>();List<String> groups=new ArrayList<>();
  for(String n:valid)if(reach.get(n).contains(n)&&!seen.contains(n)){List<String> group=new ArrayList<>();for(String m:valid)if(reach.get(n).contains(m)&&reach.get(m).contains(n)){group.add(m);seen.add(m);}groups.add("• "+String.join(", ",group));}
  String answer="Moduły Python: sprawdzone "+valid.size()+", lokalne powiązania "+edges+", grupy cykli importów "+groups.size()+", pominięte "+skipped+".";
  if(!groups.isEmpty())answer+="\n"+String.join("\n",groups.subList(0,Math.min(10,groups.size())));if(partial||skipped>0||groups.size()>10)answer+="\nZakres niepełny.";
  return answer+"\nTylko bezpośrednie importy na początku wiersza w prostych plikach .py w głównym folderze. Cykle są kandydatami, nie dowodem błędu podczas uruchomienia. Bez importowania kodu i bez zmian.";
 }
 static String run(ProjectAudit052.Reader reader,List<String> files,boolean partial){
  List<String> eligible=new ArrayList<>();for(String f:files)if(FILE.matcher(f).matches()&&!f.startsWith("__"))eligible.add(f);Collections.sort(eligible);Map<String,Set<String>> graph=new TreeMap<>();int skipped=0,total=0;
  for(String f:eligible.subList(0,Math.min(40,eligible.size()))){try{byte[] raw=ProjectAudit052.read(reader,f);if(raw.length>80000)throw new IOException("limit");if(total+raw.length>2000000){partial=true;break;}total+=raw.length;String s=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();if(s.startsWith("\ufeff"))s=s.substring(1);Scan found=imports(s);graph.put(f.substring(0,f.length()-3),found.names);partial|=found.partial;}catch(Exception e){skipped++;}}
  return report(graph,partial||eligible.size()>40,skipped);
 }
}
