package pl.localagent.ai;
import java.io.*;
import java.text.Normalizer;
import java.util.*;
import java.security.*;
import java.nio.charset.StandardCharsets;
/** A private one-file undo record. No inference, network, or provider atomicity claim. */
final class Undo050 {
 static final int LIMIT=80000;
 static boolean requested(String text){
  String f=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceAll("(?<![ .!?])[ .!?]+$","");
  return f.matches("(?:prosze )?(?:cofnij|wycofaj|odwroc) (?:ostatnia )?(?:poprawke|zmiane|edycje|zapis)(?: w projekcie)?");
 }
 static final class Record{
  final String id,project,path,target,post; final byte[] original; final boolean verified;
  Record(String id,String project,String path,String target,String post,byte[] original,boolean verified){
   this.id=id;this.project=project;this.path=path;this.target=target;this.post=post;this.original=original.clone();this.verified=verified;
  }
  Record verified(){return new Record(id,project,path,target,post,original,true);}
 }
 interface Store {Record load()throws Exception;void save(Record r)throws Exception;}
 interface Target {String identity(String path)throws Exception;byte[] read(String path)throws Exception;OutputStream open(String path,String expected)throws IOException;}
 static String sha(byte[] b)throws Exception{
  StringBuilder out=new StringBuilder();for(byte v:MessageDigest.getInstance("SHA-256").digest(b))out.append(String.format(Locale.ROOT,"%02x",v&255));return out.toString();
 }
 static Record prepare(Store s,String project,String path,String identity,byte[] before,byte[] after)throws Exception{
  if(before.length>LIMIT||after.length>LIMIT||project.isEmpty()||identity.isEmpty())throw new IOException("Nie można zachować kopii pliku.");
  Record r=new Record(UUID.randomUUID().toString(),project,path,identity,sha(after),before,false);s.save(r);return r;
 }
 static void verify(Store s,Target t,Record r)throws Exception{
  Record current=s.load();
  if(current==null||!r.id.equals(current.id)||!t.identity(r.path).equals(r.target)||!sha(t.read(r.path)).equals(r.post))throw new IOException("Nie potwierdzono historii zapisu.");
  s.save(r.verified());
 }
 static byte[] verifiedCurrent(Target t,Record r)throws Exception{
  if(!t.identity(r.path).equals(r.target))throw new IOException("Plik zmienił się od zapisu. Nie nadpiszę nowszej treści.");
  byte[] current=t.read(r.path);
  if(!sha(current).equals(r.post)||!t.identity(r.path).equals(r.target))throw new IOException("Plik zmienił się od zapisu. Nie nadpiszę nowszej treści.");
  return current;
 }
 static Record candidate(Store s,Target t,String project)throws Exception{
  Record r=s.load();if(r==null||!r.verified)throw new IOException("Nie ma potwierdzonej ostatniej poprawki do cofnięcia.");
  if(!r.project.equals(project))throw new IOException("Ostatnia poprawka dotyczy innego projektu.");
  verifiedCurrent(t,r);
  return r;
 }
 static void restore(Store s,Target t,String project,String id)throws Exception{
  Record r=candidate(s,t,project);if(!r.id.equals(id))throw new IOException("Propozycja cofnięcia nie jest aktualna.");
  // Recheck identity and exact bytes right before opening. Providers need not offer atomic replacement.
  candidate(s,t,project);
  if(!VerifiedSave049.writeVerified(r.original,()->t.open(r.path,r.target),()->t.read(r.path))||!t.identity(r.path).equals(r.target))
   throw new IOException("Nie potwierdzono cofnięcia po odczycie. Sprawdź plik; zachowałem kopię.");
  s.save(null);
 }
 static String encode(Record r)throws IOException{
  ByteArrayOutputStream buf=new ByteArrayOutputStream();
  try(DataOutputStream d=new DataOutputStream(buf)){d.writeUTF(r.id);d.writeUTF(r.project);d.writeUTF(r.path);d.writeUTF(r.target);d.writeUTF(r.post);d.writeBoolean(r.verified);d.writeInt(r.original.length);d.write(r.original);}
  return Base64.getEncoder().encodeToString(buf.toByteArray());
 }
 static Record decode(String str)throws IOException{
  if(str==null||str.isEmpty())return null;
  if(str.length()>180000)throw new IOException("Kopia przekracza limit.");
  try(DataInputStream d=new DataInputStream(new ByteArrayInputStream(Base64.getDecoder().decode(str)))){
   String id=d.readUTF(),project=d.readUTF(),path=d.readUTF(),target=d.readUTF(),post=d.readUTF();boolean verified=d.readBoolean();int n=d.readInt();
   if(n<0||n>LIMIT||!post.matches("[a-f0-9]{64}")||id.isEmpty()||project.isEmpty()||target.isEmpty())throw new IOException("Nieprawidłowa kopia.");
   byte[] original=new byte[n];d.readFully(original);if(d.read()!=-1)throw new IOException("Nieprawidłowa kopia.");
   return new Record(id,project,path,target,post,original,verified);
  }catch(IllegalArgumentException e){throw new IOException("Nieprawidłowa kopia.");}
 }
}
