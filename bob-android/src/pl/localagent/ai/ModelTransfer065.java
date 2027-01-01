package pl.localagent.ai;

import java.io.*;
import java.net.*;
import java.nio.channels.FileLock;
import java.nio.channels.OverlappingFileLockException;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.Locale;

/** Retry a pinned model transfer, retaining only an untrusted, profile-specific prefix. */
final class ModelTransfer065 {
    static final long RESERVE=256L*1024*1024;
    private static final int CHUNK=1024*1024;
    interface Progress{void bytes(long n,long total);}
    static File partial(File target){
        String name=target.getName();
        int i=name.lastIndexOf('.');
        return new File(target.getParentFile(),(i<0?name:name.substring(0,i))+".part");
    }
    static long existingPrefix(File target,long size)throws IOException{
        File part=partial(target);
        if(Files.isSymbolicLink(part.toPath()))throw new IOException("Nie używam dowiązania jako pliku częściowego modelu.");
        if(!part.exists())return 0;
        if(!part.isFile()||part.length()>size)throw new IOException("Nieprawidłowy plik częściowy modelu. Nie zmieniono go.");
        return part.length();
    }
    static long remaining(File root,ModelProfiles profile)throws IOException{
        return profile.size-existingPrefix(new File(root,profile.filename),profile.size)+RESERVE;
    }
    static void download(File root,ModelProfiles profile,Progress progress)throws Exception{
        download(new File(root,profile.filename),new URL(profile.url),profile.size,profile.sha,progress);
    }
    static void download(File target,URL url,long size,String sha,Progress progress)throws Exception{
        if(target.exists()||Files.isSymbolicLink(target.toPath()))throw new IOException("Model już istnieje. Nie nadpisano pliku.");
        File part=partial(target),lock=new File(part.getPath()+".lock");
        if(Files.isSymbolicLink(lock.toPath()))throw new IOException("Nieprawidłowa blokada pobierania.");
        try(RandomAccessFile r=new RandomAccessFile(lock,"rw")){
            FileLock guard;
            try{guard=r.getChannel().tryLock();}
            catch(OverlappingFileLockException e){throw new IOException("Trwa inne pobieranie tego modelu.",e);}
            if(guard==null)throw new IOException("Trwa inne pobieranie tego modelu.");
            try(FileLock held=guard){
                try{transfer(target,part,url,size,sha,progress);}
                catch(IOException e){
                    if(part.isFile()&&!target.exists())throw new IOException("Pobieranie nieukończone. Częściowy plik zachowany do wznowienia ("+part.length()+" B).",e);
                    throw e;
                }
            }
        }
    }
    private static void transfer(File target,File part,URL url,long size,String sha,Progress progress)throws Exception{
        if(target.exists()||Files.isSymbolicLink(target.toPath()))throw new IOException("Model już istnieje. Nie nadpisano pliku.");
        long total=existingPrefix(target,size);
        byte[] buffer=new byte[CHUNK];
        if(total==size){publish(part,target,size,sha);return;}
        TurnCeiling071.require(TurnCeiling071.Effect.REMOTE);
        HttpURLConnection c=(HttpURLConnection)url.openConnection();
        c.setConnectTimeout(20000);c.setReadTimeout(60000);
        c.setRequestProperty("Accept-Encoding","identity");
        if(total>0)c.setRequestProperty("Range","bytes="+total+"-");
        try{
            int status=c.getResponseCode();
            boolean append;
            if(status==206){
                String expected="bytes "+total+"-"+(size-1)+"/"+size;
                if(total==0||!expected.equals(c.getHeaderField("Content-Range")))throw new IOException("Nie potwierdzono zakresu wznawiania. Częściowy plik zachowany.");
                append=true;
            }else if(status==200){
                append=false;total=0;
            }else throw new IOException("Nieprawidłowy status pobierania. Częściowy plik zachowany.");
            String length=c.getHeaderField("Content-Length");
            try{
                if(length!=null&&(!length.matches("[0-9]+")||Long.parseLong(length)!=size-total))
                    throw new NumberFormatException();
            }catch(NumberFormatException e){throw new IOException("Nie potwierdzono rozmiaru odpowiedzi pobierania. Częściowy plik zachowany.");}
            String encoding=c.getHeaderField("Content-Encoding");
            if(encoding!=null&&!encoding.equalsIgnoreCase("identity"))throw new IOException("Nieoczekiwane kodowanie modelu. Częściowy plik zachowany.");
            boolean oversize=false;
            try(InputStream input=c.getInputStream();FileOutputStream output=new FileOutputStream(part,append)){
                int n;while((n=input.read(buffer))!=-1){
                    interrupted();
                    if(total+n>size){oversize=true;break;}
                    output.write(buffer,0,n);total+=n;
                    if(progress!=null)progress.bytes(total,size);
                }
            }
            if(oversize){Files.deleteIfExists(part.toPath());throw new IOException("Pobrano zbyt duży plik.");}
        }finally{c.disconnect();}
        if(total!=size)throw new IOException("Pobieranie przerwane ("+total+" z "+size+" B). Częściowy plik zachowany do wznowienia.");
        publish(part,target,size,sha);
    }
    private static void publish(File part,File target,long size,String sha)throws Exception{
        // Re-read the completed on-disk bytes; do not trust what was written
        // earlier or a cached prefix hash. The file remains partial while checked.
        MessageDigest digest=MessageDigest.getInstance("SHA-256");
        boolean magic=false;long read=0;
        try(InputStream in=new FileInputStream(part)){
            byte[] m=new byte[4];int first=in.read(m);
            if(first>0){digest.update(m,0,first);read+=first;}
            magic=first==4&&Arrays.equals(m,new byte[]{'G','G','U','F'});
            byte[] buffer=new byte[CHUNK];int n;
            while((n=in.read(buffer))!=-1){interrupted();digest.update(buffer,0,n);read+=n;if(read>size)break;}
        }
        StringBuilder actual=new StringBuilder();for(byte b:digest.digest())actual.append(String.format(Locale.ROOT,"%02x",b&255));
        if(!magic||read!=size||part.length()!=size||!actual.toString().equals(sha)){
            Files.deleteIfExists(part.toPath());
            throw new IOException("Nieprawidłowy GGUF, rozmiar lub suma SHA-256; odrzucono niekompletny plik.");
        }
        // Never overwrite an existing target. The lock serializes our transfers.
        Files.move(part.toPath(),target.toPath());
    }
    private static void interrupted()throws IOException{
        if(Thread.currentThread().isInterrupted())throw new IOException("Przerwano. Częściowy plik zachowany do wznowienia.");
    }
}
