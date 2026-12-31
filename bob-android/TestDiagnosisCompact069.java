package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.Files;
import android.os.Debug;
import org.json.*;
public final class TestDiagnosisCompact069{
 static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] x){Arrays.sort(x);return x[x.length/2];}
 static String read(File root,String path)throws Exception{return new String(Files.readAllBytes(new File(root,path).toPath()),java.nio.charset.StandardCharsets.UTF_8);}
 static String prior(File root,JSONArray list,String task)throws Exception{
  DiagnosisProtocolReference069.Scan s=DiagnosisProtocolReference069.rank(list,p->read(root,p),task);
  JSONArray out=new JSONArray();for(DiagnosisProtocolReference069.Candidate c:s.candidates)out.put(c.view());for(DiagnosisProtocolReference069.Candidate c:s.tests)out.put(c.view());
  return s.scanned+" "+s.skipped+" "+new TreeMap<>(s.fingerprints)+" "+out.toString()+" "+DiagnosisEvidenceReference069.report(s,false).text;
 }
 static String fresh(File root,JSONArray list,String task)throws Exception{
  DiagnosisProtocol.Scan s=DiagnosisProtocol.rank(list,p->read(root,p),task);
  JSONArray out=new JSONArray();for(DiagnosisProtocol.Candidate c:s.candidates)out.put(c.view());for(DiagnosisProtocol.Candidate c:s.tests)out.put(c.view());
  return s.scanned+" "+s.skipped+" "+new TreeMap<>(s.fingerprints)+" "+out.toString()+" "+DiagnosisEvidence065.report(s,false).text;
 }
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]);JSONArray list=new JSONArray();Map<File,byte[]> digests=new HashMap<>();long bytes=0;
  for(File f:root.listFiles()){list.put(f.getName());byte[] raw=Files.readAllBytes(f.toPath());bytes+=raw.length;digests.put(f,java.security.MessageDigest.getInstance("SHA-256").digest(raw));}
  String task="Rabat nie dziala",answer=fresh(root,list,task);
  yes(answer.equals(prior(root,list,task)),"exact full source rank");
  yes(answer.contains("1. core.py")&&answer.contains("Jawne wywołanie z main.py:"),"real call evidence "+answer);
  Set<String> keys=new HashSet<>(Arrays.asList("cart","total","15","discount","x2","var","snake","user","save","a_b","debug","amount","cash","price"));
  String[] terms={"var","_cart","userTotal","price_save","camelCASE","ź","15","1","x2","a_b","abcDEF","123","snake","debug","total","CASH","amount"};
  Random r=new Random(69);
  for(int i=0;i<500;i++){StringBuilder t=new StringBuilder();for(int j=0;j<30;j++)t.append(terms[r.nextInt(terms.length)]).append(" ");String text=t.toString();yes(DiagnosisEvidenceReference069.match(text,keys).equals(DiagnosisEvidence065.match(text,keys)),"tokens exact");}
  long[] oa=new long[3],na=new long[3],ot=new long[3],nt=new long[3];
  for(int i=0;i<3;i++){long a=allocated(),t=System.nanoTime();String left=prior(root,list,task);ot[i]=System.nanoTime()-t;oa[i]=allocated()-a;a=allocated();t=System.nanoTime();String right=fresh(root,list,task);nt[i]=System.nanoTime()-t;na[i]=allocated()-a;yes(left.equals(right)&&answer.equals(left),"rank exact");}
  long o=median(oa),n=median(na);yes(o>n+1024*1024,"allocation saving");
  for(Map.Entry<File,byte[]> e:digests.entrySet())yes(Arrays.equals(e.getValue(),java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(e.getKey().toPath()))),"source unchanged");
  System.out.println("Diagnosis compact069 ART actual "+list.length()+" files bytes="+bytes+" old_alloc="+o+" new_alloc="+n+" old_ns="+median(ot)+" new_ns="+median(nt)+" exact full ranking/dependencies/fingerprints and original bytes PASS");
 }
}
