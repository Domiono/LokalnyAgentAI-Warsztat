package pl.localagent.ai;
import java.io.*;
import java.nio.file.*;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Verified preview files stored in the application's private directory.
 * No external URL, image bytes, or file path is sent to the language model. */
final class ChatMedia {
    static boolean validName(String n){return n!=null&&n.matches("[0-9a-f]{64}\\.png");}
    /** Exact streamed identity of an existing content-addressed PNG or ZIP. */
    static boolean matchesFile(File f,long cap){
        try{
            String name=f.getName();if(!validName(name)&&!validArchiveName(name))return false;
            if(!f.isFile()||Files.isSymbolicLink(f.toPath()))return false;
            long size=f.length();if(size<1||size>cap)return false;
            java.security.MessageDigest digest=java.security.MessageDigest.getInstance("SHA-256");byte[] part=new byte[8192];long count=0;
            try(InputStream in=new FileInputStream(f)){int n;while((n=in.read(part))!=-1){count+=n;if(count>size)return false;digest.update(part,0,n);}}
            if(count!=size)return false;
            byte[] sum=digest.digest();String digits="0123456789abcdef";
            for(int i=0;i<sum.length;i++){int b=sum[i]&255;if(name.charAt(i*2)!=digits.charAt(b>>>4)||name.charAt(i*2+1)!=digits.charAt(b&15))return false;}
            return true;
        }catch(Exception invalid){return false;}
    }
    static byte[] readVerifiedPng068(File f)throws Exception{
        if(!validName(f.getName())||!f.isFile()||Files.isSymbolicLink(f.toPath()))throw new IOException("Nie potwierdzono nazwy obrazu.");
        byte[] raw;try(InputStream in=new FileInputStream(f)){raw=ArtifactPhoto.readBounded(in,ArtifactPhoto.MAX_PNG);}
        if(!f.getName().equals(ArtifactPhoto.sha(raw)+".png"))throw new IOException("Obraz źródłowy zmienił się; nie zapisuję kopii.");
        return raw;
    }
    static boolean validUrl(String u){return u!=null&&u.matches("https://github\\.com/[A-Za-z0-9._-]{1,100}/[A-Za-z0-9._-]{1,100}/actions/runs/[1-9][0-9]{0,20}");}
    static String save(File directory,byte[] png)throws Exception{
        if(png==null||png.length<24||png.length>ArtifactPhoto.MAX_PNG)throw new IOException("Nieprawidłowy rozmiar podglądu.");
        byte[] sig={(byte)137,80,78,71,13,10,26,10};for(int i=0;i<8;i++)if(png[i]!=sig[i])throw new IOException("Nieprawidłowy PNG.");
        if(!new String(png,12,4,StandardCharsets.US_ASCII).equals("IHDR"))throw new IOException("Nieprawidłowy PNG.");
        int w=ByteBuffer.wrap(png,16,4).getInt(),h=ByteBuffer.wrap(png,20,4).getInt();if(w<1||h<1||w>2048||h>2048)throw new IOException("Nieprawidłowe wymiary podglądu.");
        if(!directory.isDirectory()&&!directory.mkdirs())throw new IOException("Nie utworzono folderu podglądów.");
        String name=ArtifactPhoto.sha(png)+".png";File file=new File(directory,name);
        if(Files.isSymbolicLink(file.toPath()))throw new IOException("Niezgodny podgląd.");
        if(!file.isFile()){
            File tmp=File.createTempFile("preview-",".tmp",directory);
            try{try(FileOutputStream out=new FileOutputStream(tmp)){out.write(png);out.getFD().sync();}Files.move(tmp.toPath(),file.toPath(),StandardCopyOption.REPLACE_EXISTING);}finally{tmp.delete();}
        }
        // Exact comparison, not a size/mtime or hash-only shortcut. Keep
        // only a bounded block instead of copying the complete saved PNG.
        if(!file.isFile()||Files.isSymbolicLink(file.toPath())||file.length()!=png.length)
            throw new IOException("Niezgodny podgląd.");
        try(InputStream in=new FileInputStream(file)){
            byte[] chunk=new byte[8192];int offset=0;
            while(offset<png.length){
                int n=in.read(chunk,0,Math.min(chunk.length,png.length-offset));
                if(n<=0)throw new IOException("Niezgodny podgląd.");
                for(int i=0;i<n;i++)if(chunk[i]!=png[offset+i])throw new IOException("Niezgodny podgląd.");
                offset+=n;
            }
            if(in.read()!=-1)throw new IOException("Niezgodny podgląd.");
        }
        return name;
    }
    /** The verified downloaded bytes stay binary, owned by a single poll.
     * A model archive can only enter this holder after the complete remote
     * validation pass. No JSON/base64 or secondary validation/extraction. */
    static final class Remote067 {
        private final byte[] preview,archive;
        private Remote067(byte[] preview,byte[] archive){this.preview=preview;this.archive=archive;}
        static Remote067 photo(byte[] preview){return new Remote067(preview,null);}
        static Remote067 model(byte[] archive)throws Exception{return new Remote067(ArtifactModel.preview(archive),archive);}
        static final class Saved {
            final String image,modelZip;
            Saved(String i,String m){image=i;modelZip=m;}
        }
        Saved persist(File directory)throws Exception{
            String image=save(directory,preview);
            // Constructor's model factory has already validated exact bytes.
            String modelZip=archive==null?null:saveArchiveBytes(directory,archive);
            return new Saved(image,modelZip);
        }
        long payloadBytes(){return (long)preview.length+(archive==null?0:archive.length);}
    }
    static boolean validArchiveName(String n){return n!=null&&n.matches("[0-9a-f]{64}\\.zip");}
    static String saveArchive(File directory,byte[] archive)throws Exception{
        ArtifactModel.preview(archive);
        return saveArchiveBytes(directory,archive);
    }
    // Only for locally generated and measured GLB copies, never downloaded archives.
    static String saveLocalArchive(File directory,byte[] archive)throws Exception{
        return saveArchiveBytes(directory,archive);
    }
    private static String saveArchiveBytes(File directory,byte[] archive)throws Exception{
        if(archive==null||archive.length<1||archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException("Nieprawidłowy rozmiar archiwum.");
        if(!directory.isDirectory()&&!directory.mkdirs())throw new IOException("Nie utworzono folderu podglądów.");
        String name=ArtifactPhoto.sha(archive)+".zip";File f=new File(directory,name);File tmp=File.createTempFile("model-",".tmp",directory);
        try{try(FileOutputStream out=new FileOutputStream(tmp)){out.write(archive);out.getFD().sync();}Files.move(tmp.toPath(),f.toPath(),StandardCopyOption.REPLACE_EXISTING);}finally{tmp.delete();}
        return name;
    }
    static JSONObject attach(JSONObject row,String image,String url)throws JSONException{
        if(!"assistant".equals(row.optString("role")))throw new IllegalArgumentException("Załącznik tylko do odpowiedzi.");
        if(validName(image))row.put("image",image);
        if(validUrl(url))row.put("result_url",url);
        return row;
    }
}
