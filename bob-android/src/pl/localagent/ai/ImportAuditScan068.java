package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
/** One bounded import-audit task. No persisted document IDs or old results. */
final class ImportAuditScan068 {
 static final String LOW="Przerwałem audyt importów: system zgłasza bardzo mało wolnego RAM-u. Nie potwierdzam częściowego wyniku. Zamknij inne aplikacje i spróbuj ponownie.";
 static final class Pressure extends IOException {Pressure(){super(LOW);}}
 interface Guard {void check()throws Exception;}
 interface Snapshot {Index list()throws Exception;}
 interface Reader {byte[] read(String documentId)throws Exception;}
 static final class Index{
  final Map<String,String> ids=new TreeMap<>();final Set<String> documents=new HashSet<>();final Set<String> files=new TreeSet<>();boolean limited;
  void add(String path,String id,boolean file)throws IOException{
   if(path==null||path.length()>2048||id==null||id.isEmpty()||id.length()>8192||ids.size()>=350||ids.containsKey(path)||!documents.add(id))
    throw new IOException("Nie potwierdzono jednoznacznego dokumentu w projekcie.");
   ids.put(path,id);if(file)files.add(path);
  }
  boolean same(Index other){return other!=null&&!limited&&!other.limited&&ids.equals(other.ids)&&files.equals(other.files);}
 }
 static String run(Snapshot snapshot,Reader reader,Guard guard)throws Exception{
  guard.check();Index first=snapshot.list();if(first.limited)return ProjectImportAudit065.BAD;
  Map<String,String> sources=new TreeMap<>(),marks=new TreeMap<>();long total=0;
  for(String p:first.files)if(p.endsWith(".py")){
   guard.check();
   if(sources.size()>=60)return ProjectImportAudit065.BAD;
   byte[] raw=reader.read(first.ids.get(p));total+=raw.length;
   if(raw.length>80000||total>2000000)return ProjectImportAudit065.BAD;
   String body=StandardCharsets.UTF_8.newDecoder().decode(java.nio.ByteBuffer.wrap(raw)).toString();
   sources.put(p,body.startsWith("\ufeff")?body.substring(1):body);
   marks.put(p,ProjectAudit052.hash(raw));
  }
  guard.check();String answer=ProjectImportAudit065.inspect(first.files,sources);sources.clear();
  guard.check();Index live=snapshot.list();if(!first.same(live))return ProjectImportAudit065.STALE;
  for(String p:marks.keySet()){
   guard.check();byte[] raw=reader.read(live.ids.get(p));
   if(raw.length>80000||!marks.get(p).equals(ProjectAudit052.hash(raw)))return ProjectImportAudit065.STALE;
  }
  // Detect renamed/rebound IDs during final byte recheck; still sequential
  // evidence, not an atomic filesystem snapshot or cache of future results.
  guard.check();if(!first.same(snapshot.list()))return ProjectImportAudit065.STALE;
  guard.check();return answer;
 }
}
