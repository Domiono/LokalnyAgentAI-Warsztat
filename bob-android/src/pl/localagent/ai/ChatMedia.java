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
    static boolean validUrl(String u){return u!=null&&u.matches("https://github\\.com/[A-Za-z0-9._-]{1,100}/[A-Za-z0-9._-]{1,100}/actions/runs/[1-9][0-9]{0,20}");}
    static String save(File directory,byte[] png)throws Exception{
        if(png==null||png.length<24||png.length>ArtifactPhoto.MAX_PNG)throw new IOException("Nieprawidłowy rozmiar podglądu.");
        byte[] sig={(byte)137,80,78,71,13,10,26,10};for(int i=0;i<8;i++)if(png[i]!=sig[i])throw new IOException("Nieprawidłowy PNG.");
        if(!new String(png,12,4,StandardCharsets.US_ASCII).equals("IHDR"))throw new IOException("Nieprawidłowy PNG.");
        int w=ByteBuffer.wrap(png,16,4).getInt(),h=ByteBuffer.wrap(png,20,4).getInt();if(w<1||h<1||w>2048||h>2048)throw new IOException("Nieprawidłowe wymiary podglądu.");
        if(!directory.isDirectory()&&!directory.mkdirs())throw new IOException("Nie utworzono folderu podglądów.");
        String name=ArtifactPhoto.sha(png)+".png";File file=new File(directory,name);
        if(!file.isFile()){
            File tmp=File.createTempFile("preview-",".tmp",directory);
            try{try(FileOutputStream out=new FileOutputStream(tmp)){out.write(png);out.getFD().sync();}Files.move(tmp.toPath(),file.toPath(),StandardCopyOption.REPLACE_EXISTING);}finally{tmp.delete();}
        }
        byte[] cached=Files.readAllBytes(file.toPath());if(!java.util.Arrays.equals(cached,png))throw new IOException("Niezgodny podgląd.");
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
