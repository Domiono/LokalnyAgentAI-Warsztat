package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Existing diagnosis scope, read-only snapshot and review; no file save or model dispatch. */
final class PythonCallHost072{
 static final String TITLE="Powiązane wywołania Python (kontrola statyczna)",STALE=PackageImportRepair066.STALE;
 static boolean eligible(Set<String> paths){
  List<String> py=new ArrayList<>();Set<String> folded=new HashSet<>();
  for(String p:paths)if(p.toLowerCase(Locale.ROOT).endsWith(".py")){if(!PythonCallContract072.FILE.matcher(p).matches()||!folded.add(p.toLowerCase(Locale.ROOT))||DiagnosisProtocol.testFile(p))return false;py.add(p);}
  return py.size()>=3&&py.size()<=8&&py.stream().allMatch(p->p.startsWith("src/")==py.get(0).startsWith("src/"));
 }
 static String issue(String s){
  if(s.startsWith("unexpected:"))return "nieznany argument "+s.substring(11);
  if(s.startsWith("missing:"))return "brakuje argumentu "+s.substring(8);
  if(s.startsWith("duplicate:"))return "powtórzony argument "+s.substring(10);
  return "za dużo argumentów pozycyjnych";
 }
 static class Choice{final String old,next;final int start;Choice(String o,String n,int p){old=o;next=n;start=p;}}
 static Choice unique(PythonCallContract072.Call c){
  List<String> bad=new ArrayList<>();for(String p:c.issues)if(p.startsWith("unexpected:"))bad.add(p.substring(11));if(bad.size()!=1)return null;
  String old=bad.get(0);int at=c.names.indexOf(old);if(at<0)return null;
  List<String> options=new ArrayList<>();
  for(String key:c.signature.params){
   if(c.names.contains(key))continue;
   PythonCallContract072.Call probe=new PythonCallContract072.Call();probe.names.addAll(c.names);probe.names.set(at,key);
   PythonCallContract072.bind(probe,c.signature);if(probe.issues.isEmpty())options.add(key);
  }
  if(options.size()!=1)return null;
  Matcher m=Pattern.compile("\\b"+Pattern.quote(old)+"(?=\\s*=)").matcher(c.raw);if(!m.find())return null;int start=m.start();if(m.find())return null;
  return new Choice(old,options.get(0),start);
 }
 static String report(String goal,Map<String,String> sources,String project,boolean allow,boolean whole)throws Exception{
  PythonCallContract072.Report proof=PythonCallContract072.inspect(sources,project);if(!proof.status.equals("structural_only"))return null;
  if(proof.faults()==0)return whole?TITLE+". Sprawdziłem "+proof.calls.size()+" prostych wywołań w widocznym zakresie. Nie wykryłem konfliktu argumentów. Nie uruchomiłem kodu ani nie zmieniłem projektu.":null;
  Set<String> relevant=new HashSet<>();
  if(!whole){DiagnosisProtocol.Scan rank=DiagnosisProtocol.rank(new JSONArray(new TreeSet<>(sources.keySet())),sources::get,goal);for(DiagnosisProtocol.Candidate c:rank.candidates)if(c.score>=5)relevant.add(c.path);if(rank.skipped>0||relevant.isEmpty())return null;}
  List<PythonCallContract072.Call> faults=new ArrayList<>();
  for(PythonCallContract072.Call c:proof.calls)if(!c.issues.isEmpty()&&(whole||relevant.contains(c.path)||relevant.contains(c.target)))faults.add(c);
  if(faults.isEmpty()||faults.size()>8)return null;
  StringBuilder out=new StringBuilder(TITLE+". Błędne wiązania argumentów w sprawdzonym zakresie: "+faults.size()+".");
  for(PythonCallContract072.Call c:faults){List<String> reasons=new ArrayList<>();for(String i:c.issues)reasons.add(issue(i));
   out.append("\n").append(c.path).append(":").append(c.line).append(" → ").append(c.target).append(":").append(c.decl).append(" (").append(c.alias).append(" → ").append(c.fn).append("): ").append(String.join("; ",reasons)).append(".");}
  if(allow){
   Map<String,String[]> overlay=new TreeMap<>();List<String> changes=new ArrayList<>();boolean unique=faults.size()==proof.faults()&&faults.size()<=4;
   if(unique)for(PythonCallContract072.Call c:faults){
    Choice ch=unique(c);if(ch==null){unique=false;break;}String[] rows=overlay.computeIfAbsent(c.path,p->sources.get(p).split("(?<=\\n)",-1));String raw=rows[c.line-1];
    if(!raw.startsWith(c.raw)){unique=false;break;}rows[c.line-1]=raw.substring(0,ch.start)+ch.next+raw.substring(ch.start+ch.old.length());
    changes.add(c.path+":"+c.line+" — "+ch.old+" → "+ch.next);
   }
   if(unique){Map<String,String> candidate=new TreeMap<>(sources);for(Map.Entry<String,String[]> e:overlay.entrySet())candidate.put(e.getKey(),String.join("",e.getValue()));
    PythonCallContract072.Review r=PythonCallContract072.reviewUnique(sources,Collections.singletonList(candidate),project,proof.scope,true);
    unique=r.status.equals("review_only");if(unique){out.append("\nKandydat do oceny (bez zapisu): ");for(String c:changes)out.append("\n").append(c);out.append("\nWiązania błędne: ").append(r.faultsBefore).append(" → ").append(r.faultsAfter).append(". Jedyna sprawdzona zmiana nazw argumentów w tym ograniczonym zakresie; nie potwierdza zamiaru ani działania programu.");}
   }
   if(!unique)out.append("\nNie ma jednej potwierdzonej zmiany nazw argumentów. Nie przygotowałem kandydata.");
  }
  out.append("\nPotwierdziłem konflikt argumentów w tym prostym zapisie, nie przyczynę całej awarii. Nie uruchomiłem kodu ani nie zmieniłem projektu. To kontrola jawnych importów i prostych wywołań, nie pełny parser Pythona.");
  return out.length()<=1800?out.toString():null;
 }
 static String scan(String goal,String project,boolean allow,boolean whole,ImportAuditScan068.Snapshot listing,ImportAuditScan068.Reader reader,ImportAuditScan068.Guard guard)throws Exception{
  guard.check();ImportAuditScan068.Index first=listing.list();if(first.limited||!eligible(first.files))return null;
  Map<String,String> src=new TreeMap<>();Map<String,byte[]> marks=new TreeMap<>();int total=0;
  for(String p:first.files)if(p.endsWith(".py")){guard.check();byte[] raw=reader.read(first.ids.get(p));total+=raw.length;if(raw.length>16000||total>128000)return null;src.put(p,StandardCharsets.UTF_8.newDecoder().decode(java.nio.ByteBuffer.wrap(raw)).toString());marks.put(p,raw);}
  String answer=report(goal,src,project,allow,whole);if(answer==null)return null;
  guard.check();ImportAuditScan068.Index live=listing.list();if(!first.same(live))throw new IOException(STALE);
  for(String p:marks.keySet()){guard.check();if(!Arrays.equals(marks.get(p),reader.read(live.ids.get(p))))throw new IOException(STALE);}
  guard.check();if(!first.same(listing.list()))throw new IOException(STALE);guard.check();return answer;
 }
}
