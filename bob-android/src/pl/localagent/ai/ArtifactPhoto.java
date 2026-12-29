package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.charset.StandardCharsets;
import java.nio.ByteBuffer;
import java.security.*;
import org.json.*;

final class ArtifactPhoto {
    static final int MAX_ZIP=8*1024*1024,MAX_PNG=6*1024*1024;
    static byte[] readBounded(InputStream in,int max)throws IOException{
        ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[8192];int n;
        while((n=in.read(b))!=-1){if(out.size()+n>max)throw new IOException("Plik przekracza limit.");out.write(b,0,n);}return out.toByteArray();
    }
    static String sha(byte[] b)throws Exception{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
    static byte[] extract(byte[] zip)throws Exception{
        if(zip==null||zip.length==0||zip.length>MAX_ZIP)throw new IOException("Nieprawidłowe archiwum obrazu.");
        byte[] png=null,report=null;int count=0;
        try(ZipInputStream z=new ZipInputStream(new ByteArrayInputStream(zip))){ZipEntry entry;
            while((entry=z.getNextEntry())!=null){if(++count>2||entry.isDirectory())throw new IOException("Nieoczekiwany układ archiwum.");String name=entry.getName();
                if(name.equals("image.png")&&png==null)png=readBounded(z,MAX_PNG);
                else if(name.equals("report.json")&&report==null)report=readBounded(z,65536);
                else throw new IOException("Nieoczekiwany plik archiwum.");z.closeEntry();}
        }
        if(count!=2||png==null||report==null||png.length<24)throw new IOException("Brak obrazu lub raportu.");
        byte[] sig={(byte)137,80,78,71,13,10,26,10};for(int i=0;i<8;i++)if(png[i]!=sig[i])throw new IOException("Nieprawidłowy PNG.");
        if(!new String(png,12,4,StandardCharsets.US_ASCII).equals("IHDR")||ByteBuffer.wrap(png,16,8).getInt()!=512||ByteBuffer.wrap(png,20,4).getInt()!=512)throw new IOException("Nieprawidłowe wymiary.");
        JSONObject json=new JSONObject(new String(report,StandardCharsets.UTF_8));if(!sha(png).equals(json.optString("sha256")))throw new IOException("Obraz nie zgadza się z raportem.");return png;
    }
}
