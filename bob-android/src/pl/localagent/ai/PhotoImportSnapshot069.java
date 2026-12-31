package pl.localagent.ai;
import java.io.*;
import java.security.*;
import java.util.Arrays;

/** Private bounded single-read snapshot, not a second read of mutable SAF input. */
final class PhotoImportSnapshot069 implements AutoCloseable {
    static final int LIMIT=20*1024*1024, CHUNK=8192;
    private static final byte[] PNG={(byte)137,80,78,71,13,10,26,10};
    final File file; final String sha256; final long bytes;
    private PhotoImportSnapshot069(File file,String sha256,long bytes){this.file=file;this.sha256=sha256;this.bytes=bytes;}
    static PhotoImportSnapshot069 capture(File cache,InputStream in)throws Exception{
        if(in==null)throw new IOException("Brak odczytu.");
        File f=File.createTempFile("bob-png-source-069-", ".png", cache);
        boolean success=false;
        try{
            MessageDigest sum=MessageDigest.getInstance("SHA-256");long n=0;byte[] chunk=new byte[CHUNK];byte[] signature=new byte[8];int count;
            try(FileOutputStream out=new FileOutputStream(f)){
                while(true){
                    if(Thread.currentThread().isInterrupted())throw new InterruptedIOException("Anulowano odczyt PNG.");
                    count=in.read(chunk);if(count<0)break;if(count==0)throw new IOException("Brak postępu odczytu PNG.");
                    if(n+count>LIMIT)throw new IOException("PNG większy niż 20 MB.");
                    if(n<8)System.arraycopy(chunk,0,signature,(int)n,Math.min(count,8-(int)n));
                    sum.update(chunk,0,count);out.write(chunk,0,count);n+=count;
                }
                out.flush();
            }
            if(n<33||!Arrays.equals(signature,PNG))throw new IOException("Nieprawidłowy PNG.");
            if(Thread.currentThread().isInterrupted())throw new InterruptedIOException("Anulowano odczyt PNG.");
            StringBuilder hex=new StringBuilder(64);for(byte b:sum.digest()){int v=b&255;hex.append("0123456789abcdef".charAt(v>>>4)).append("0123456789abcdef".charAt(v&15));}
            PhotoImportSnapshot069 result=new PhotoImportSnapshot069(f,hex.toString(),n);success=true;return result;
        }finally{if(!success&&!f.delete()&&f.exists())throw new IOException("Nie usunięto tymczasowego PNG.");}
    }
    @Override public void close()throws IOException{if(!file.delete()&&file.exists())throw new IOException("Nie usunięto tymczasowego PNG.");}
}
