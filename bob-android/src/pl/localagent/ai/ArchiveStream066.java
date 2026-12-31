package pl.localagent.ai;
import java.io.*;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Locale;

/** Bounded byte-preserving export, independent of decoded previews. */
final class ArchiveStream066{
    static final int BUFFER=8192;
    static long length(File source,long cap)throws IOException{
        if(!source.isFile()||Files.isSymbolicLink(source.toPath()))throw new IOException("Archiwum niedostępne.");
        long n=source.length();if(n<1||n>cap)throw new IOException("Nieprawidłowy rozmiar archiwum.");return n;
    }
    static void copy(InputStream in,OutputStream out,long expected,long cap)throws IOException{
        if(expected<1||expected>cap)throw new IOException("Nieprawidłowy rozmiar archiwum.");
        byte[] buffer=new byte[BUFFER];long remaining=expected;
        while(remaining>0){
            int n=in.read(buffer,0,(int)Math.min(buffer.length,remaining));
            if(n<=0)throw new IOException("Niepełne archiwum.");
            out.write(buffer,0,n);remaining-=n;
        }
        if(in.read()!=-1)throw new IOException("Rozmiar archiwum zmienił się podczas odczytu.");
        out.flush();
    }

    interface OpenOut{OutputStream open()throws IOException;}
    interface OpenIn{InputStream open()throws IOException;}
    private static MessageDigest digest()throws IOException{
        try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new IOException(e);}
    }
    private static String hex(byte[] bytes){StringBuilder s=new StringBuilder();for(byte b:bytes)s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();}
    /** Source filename is content-addressed. Verify before opening the destination,
        verify the streamed bytes again, then reopen the actual destination. */
    static void verifiedExport(File source,long cap,OpenOut destination,OpenIn readBack)throws IOException{
        long n=length(source,cap);String name=source.getName();
        if(!name.matches("[a-f0-9]{64}\\.zip"))throw new IOException("Nie potwierdzono nazwy archiwum.");
        String expected=name.substring(0,64);
        try(InputStream in=new FileInputStream(source)){
            if(!expected.equals(fingerprint(in,null,n,cap)))throw new IOException("Archiwum źródłowe zmieniło się przed zapisem.");
        }
        try(InputStream in=new FileInputStream(source);OutputStream out=destination.open()){
            if(out==null)throw new IOException("Brak dostępu do pliku.");
            if(!expected.equals(fingerprint(in,out,n,cap)))throw new IOException("Archiwum źródłowe zmieniło się podczas zapisu.");
            out.flush();
        }
        try(InputStream in=readBack.open()){
            if(in==null||!expected.equals(fingerprint(in,null,n,cap)))throw new IOException("Nie potwierdzono treści zapisanego modelu.");
        }
    }
    private static String fingerprint(InputStream in,OutputStream out,long expected,long cap)throws IOException{
        if(expected<1||expected>cap)throw new IOException("Nieprawidłowy rozmiar archiwum.");
        MessageDigest sha=digest();byte[] buffer=new byte[BUFFER];long remaining=expected;
        while(remaining>0){
            int n=in.read(buffer,0,(int)Math.min(buffer.length,remaining));
            if(n<=0)throw new IOException("Niepełne archiwum.");
            sha.update(buffer,0,n);if(out!=null)out.write(buffer,0,n);remaining-=n;
        }
        if(in.read()!=-1)throw new IOException("Rozmiar archiwum zmienił się podczas odczytu.");
        return hex(sha.digest());
    }
}
