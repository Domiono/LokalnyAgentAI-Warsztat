package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.*;
import org.json.*;

/** One requested new GLB: verified source ZIP -> private temp GLB -> exact destination. */
final class ProjectModelSaveStream069 {
 static final int BUFFER=8192,LIMIT=ProjectModelSave064.LIMIT;
 static void need(boolean b)throws IOException{ProjectModelSave064.need(b);}
 static MessageDigest digest()throws Exception{return MessageDigest.getInstance("SHA-256");}
 static String hex(byte[] b){StringBuilder s=new StringBuilder(64);String digits="0123456789abcdef";for(byte x:b){int n=x&255;s.append(digits.charAt(n>>>4)).append(digits.charAt(n&15));}return s.toString();}
 static void checkInterrupted()throws InterruptedIOException{if(Thread.currentThread().isInterrupted())throw new InterruptedIOException("Przerwano zapis modelu.");}
 // Count physical compressed bytes, including ZIP read-ahead and central directory.
 static final class Bounded extends FilterInputStream {
  final long expected;long read;
  Bounded(InputStream in,long expected){super(in);this.expected=expected;}
  private void advance(int n)throws IOException{if(n>0){read+=n;if(read>expected)throw new IOException("Rozmiar ZIP zmienił się.");}}
  @Override public int read(byte[] b,int off,int len)throws IOException{int n=super.read(b,off,len);advance(n);return n;}
  @Override public int read()throws IOException{int n=super.read();if(n!=-1)advance(1);return n;}
 }
 static final class Staged implements AutoCloseable {
  final File file;final long size;final String sha;final GlbScene060.Metrics metrics;
  Staged(File file,long size,String sha,GlbScene060.Metrics m){this.file=file;this.size=size;this.sha=sha;metrics=m;}
  void writeVerified(ArchiveStream066.OpenOut destination,ArchiveStream066.OpenIn readBack)throws Exception{
   need(file.isFile()&&!Files.isSymbolicLink(file.toPath())&&file.length()==size);
   // Check exact bytes from validated staging before opening destination.
   try(InputStream in=new FileInputStream(file)){need(sha.equals(fingerprint(in,null,size)));}
   try(InputStream in=new FileInputStream(file);OutputStream out=destination.open()){
    need(out!=null);need(sha.equals(fingerprint(in,out,size)));out.flush();
   }
   // Actual destination must be bit-for-bit equal to the staged model.
   MessageDigest h=digest();byte[] a=new byte[BUFFER],b=new byte[BUFFER];
   try(InputStream expected=new FileInputStream(file);InputStream actual=readBack.open()){
    need(actual!=null);long remain=size;
    while(remain>0){checkInterrupted();int n=(int)Math.min(BUFFER,remain);fill(expected,a,n);fill(actual,b,n);for(int i=0;i<n;i++)need(a[i]==b[i]);h.update(a,0,n);remain-=n;}
    need(expected.read()==-1&&actual.read()==-1&&sha.equals(hex(h.digest())));
   }
  }
  @Override public void close()throws IOException{if(!file.delete()&&file.exists())throw new IOException("Nie usunięto tymczasowego modelu.");}
 }
 private static void fill(InputStream in,byte[] buf,int want)throws IOException{int pos=0;while(pos<want){int n=in.read(buf,pos,want-pos);if(n<=0)throw new IOException("Niepełny zapis modelu.");pos+=n;}}
 private static String fingerprint(InputStream in,OutputStream out,long size)throws Exception{
  need(size>=28&&size<=LIMIT);byte[] b=new byte[BUFFER];MessageDigest h=digest();long remain=size;
  while(remain>0){checkInterrupted();int n=(int)Math.min(BUFFER,remain);fill(in,b,n);h.update(b,0,n);if(out!=null)out.write(b,0,n);remain-=n;}
  need(in.read()==-1);return hex(h.digest());
 }
 static Staged extract(File cache,File archiveFile)throws Exception{
  long compressed=ArchiveStream066.length(archiveFile,ArtifactPhoto.MAX_ZIP);String name=archiveFile.getName();need(ChatMedia.validArchiveName(name));
  File temp=File.createTempFile("verified-save-069-",".glb",cache);boolean success=false;
  try{
   MessageDigest sourceHash=digest(),modelHash=digest();Set<String> names=new HashSet<>();long total=0,size=0;boolean found=false;
   byte[] buffer=new byte[BUFFER];
   try(Bounded bounded=new Bounded(new FileInputStream(archiveFile),compressed);DigestInputStream hashed=new DigestInputStream(bounded,sourceHash)){
    // ZipInputStream may stop at the central directory and may read ahead.
    // Hash its physical reads once, then drain the remaining compressed bytes.
    try(ZipInputStream z=new ZipInputStream(new FilterInputStream(hashed){@Override public void close(){}})){
     ZipEntry e;while((e=z.getNextEntry())!=null){checkInterrupted();String n=e.getName();need(!e.isDirectory()&&n.matches("[A-Za-z0-9_-][A-Za-z0-9_.-]{0,119}")&&names.add(n.toLowerCase(Locale.ROOT))&&names.size()<=32);
      boolean model=n.equals("model.glb");if(model)found=true;
      try(OutputStream out=model?new FileOutputStream(temp):null){
       int len;while((len=z.read(buffer))!=-1){checkInterrupted();need(len>0);total+=len;need(total<=64L*1024*1024);
        if(model){size+=len;need(size<=LIMIT);out.write(buffer,0,len);modelHash.update(buffer,0,len);}}
      }
      z.closeEntry();
     }
    }
    int k;while((k=hashed.read(buffer))!=-1){checkInterrupted();need(k>0);}
    need(bounded.read==compressed&&name.equals(hex(sourceHash.digest())+".zip"));
   }
   need(found&&size>=28&&temp.length()==size);
   GlbScene060.Metrics m=new GlbScene060.Metrics();
   try(FileInputStream in=new FileInputStream(temp)){
    GlbScene060.inspect(in.getChannel(),null,null,m);
    ByteBuffer h=GlbBounds059.read(in.getChannel(),12,4);int n=h.getInt();
    need(n>=0&&n<=2000000&&20L+n<=size);
    JSONObject doc=new JSONObject(StandardCharsets.UTF_8.newDecoder().decode(GlbBounds059.read(in.getChannel(),20,n)).toString());
    JSONArray images=doc.optJSONArray("images");if(images!=null)for(int i=0;i<images.length();i++){JSONObject r=images.getJSONObject(i);need(!r.has("uri")&&r.has("bufferView"));}
   }
   Staged result=new Staged(temp,size,hex(modelHash.digest()),m);success=true;return result;
  }finally{if(!success&&!temp.delete()&&temp.exists())throw new IOException("Nie usunięto tymczasowego modelu.");}
 }
}
