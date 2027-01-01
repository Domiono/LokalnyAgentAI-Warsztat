package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
public final class TestLocalChoice072{
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 static ImportAuditScan068.Index listing(Map<String,String> m)throws Exception{ImportAuditScan068.Index i=new ImportAuditScan068.Index();for(String p:m.keySet())i.add(p,"doc:"+p,true);return i;}
 public static void main(String[] args)throws Exception{
  LocalDiagnosticChoice072 c=new LocalDiagnosticChoice072("owner",10);need(!c.take(c.token,"wrong",true,11),"owner");need(!c.take("wrong","owner",true,11),"token");need(!c.take(c.token,"owner",false,11),"consent");
  need(c.take(c.token,"owner",true,11),"valid");need(!c.take(c.token,"owner",true,12),"replay");
  LocalDiagnosticChoice072 e=new LocalDiagnosticChoice072("owner",0);need(!e.take(e.token,"owner",true,180001),"expiry");
  Map<String,String> m=new TreeMap<>();m.put("taxi.py","def ride(distance, price=4, pickup=9):\n    return distance * price + pickup\n");m.put("trip.py","from taxi import ride as cost\ncharge = cost(6, per_km=8)\n");m.put("report.py","from taxi import ride as fare\ndef report():\n    return fare(pickup=12)\n");m.put("notes.py","def title(value='Przejazd'):\n    return value\n");
  int[] count={0};String answer=PythonCallHost072.scan(LocalDiagnosticChoice072.LABEL,"project",false,true,()->listing(m),id->{count[0]++;return m.get(id.substring(4)).getBytes(StandardCharsets.UTF_8);},()->{});
  need(answer!=null&&answer.contains("trip.py:2 → taxi.py:1")&&answer.contains("brakuje argumentu distance")&&answer.contains("report.py:3 → taxi.py:1")&&answer.contains("nieznany argument per_km"),"binding");
  need(!answer.contains("Kandydat do oceny")&&count[0]==8,"read only");
  int[] late={0};try{PythonCallHost072.scan(LocalDiagnosticChoice072.LABEL,"project",false,true,()->{ImportAuditScan068.Index i=listing(m);if(++late[0]>2)i.ids.put("report.py","changed");return i;},id->m.get(id.substring(4)).getBytes(StandardCharsets.UTF_8),()->{});throw new AssertionError("late scope accepted");}catch(IOException expected){need(PythonCallHost072.STALE.equals(expected.getMessage()),"wrong error");}
  System.out.println(answer);
  System.out.println("PASS JVM one-use owner/expiry/consent/replay + exact selected call proof 8 reads + late SAF ID hold");
 }
}
