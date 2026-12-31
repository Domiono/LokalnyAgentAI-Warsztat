package pl.localagent.ai;
import java.io.*;
import java.nio.file.Files;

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
}
