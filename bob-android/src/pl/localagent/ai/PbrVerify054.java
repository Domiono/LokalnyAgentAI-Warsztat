package pl.localagent.ai;

import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.zip.CRC32;
import java.util.zip.Inflater;
import org.json.JSONArray;
import org.json.JSONObject;

/** Check local material files and optionally retain their validated scanlines. */
final class PbrVerify054 {
    static final String[] NAMES = {"basecolor.png", "normal.png", "roughness.png", "height.png"};
    static final int CAP = 6 * 1024 * 1024;
    static final String INVALID = "Nie potwierdziłem kompletności lub integralności ostatnich map PBR. Nie wygenerowałem nowych.";
    static final String EMPTY = "Nie ma zapisanego materiału PBR do sprawdzenia w bieżącej historii.";

    static final class Material {
        final int n;
        final boolean metal;
        final JSONObject recipe;
        final byte[][] maps = new byte[4][];
        int seams;
        String id;
        final String[] fingerprints = new String[5];

        Material(int n, JSONObject recipe) {
            this.n = n;
            this.recipe = recipe;
            this.metal = "metal".equals(recipe.optString("kind"));
        }
    }

    static boolean requested(String text) {
        return Arrays.asList("sprawdz ostatni material pbr", "sprawdz zapisane mapy pbr",
                "zweryfikuj ostatnia teksture pbr").contains(NaturalChat.fold(text).replaceFirst("[ ?!.]+$",""));
    }

    static byte[] read(File dir, String name, int cap) throws Exception {
        File f = new File(dir.getCanonicalFile(), name);
        if (!f.isFile() || !f.getCanonicalFile().equals(f) || f.length() > cap)
            throw new IOException("Niedostępna mapa.");
        try (InputStream in = new FileInputStream(f)) {
            return ArtifactPhoto.readBounded(in, cap);
        }
    }

    static boolean map(byte[] raw, int n, int channels) throws Exception {
        return scan(raw, n, channels, null, 0);
    }

    private static boolean scan(byte[] raw, int n, int channels, byte[][] maps, int index) throws Exception {
        if ((n!=256 && n!=512 && n!=1024) || (channels!=1 && channels!=3) || raw.length<45 || raw.length>CAP ||
                !Arrays.equals(Arrays.copyOf(raw,8),new byte[]{(byte)137,80,78,71,13,10,26,10}))
            throw new IOException("PNG");
        ByteBuffer b = ByteBuffer.wrap(raw);
        if (b.getInt(8)!=13 || b.getInt(12)!=0x49484452 || b.getInt(16)!=n || b.getInt(20)!=n ||
                raw[24]!=8 || raw[25]!=(channels==3?2:0) || raw[26]!=0 || raw[27]!=0 || raw[28]!=0)
            throw new IOException("Format");
        CRC32 crc = new CRC32();
        crc.update(raw,12,17);
        if ((int)crc.getValue()!=b.getInt(29)) throw new IOException("CRC");
        int stride = n*channels+1, expected = n*stride;
        byte[] pixels = new byte[expected+1];
        // Supply compressed chunks in place. Keep each zero-filter byte so
        // the sphere preview need not allocate a second copy of the pixels.
        int pos = 33, count = 0;
        boolean ended = false;
        Inflater inf = new Inflater();
        try {
            while (pos+12 <= raw.length) {
                int size = b.getInt(pos), kind = b.getInt(pos+4);
                long end = (long)pos+12+size;
                if (size<0 || end>raw.length) throw new IOException("Chunk");
                crc.reset();
                crc.update(raw, pos+4, size+4);
                if ((int)crc.getValue()!=b.getInt((int)end-4)) throw new IOException("CRC");
                if (kind == 0x49444154) {
                    if (inf.finished() && size>0) throw new IOException("Dodatkowe dane PNG");
                    inf.setInput(raw, pos+8, size);
                    while (!inf.finished() && !inf.needsInput() && count<pixels.length) {
                        int k = inf.inflate(pixels, count, pixels.length-count);
                        count += k;
                        if (k==0 && !inf.finished() && !inf.needsInput())
                            throw new IOException("Dane PNG");
                    }
                    if (inf.getRemaining()!=0 || count>expected) throw new IOException("Dane PNG");
                } else if (kind==0x49454e44 && size==0 && end==raw.length) {
                    ended = true;
                    break;
                } else {
                    throw new IOException("Niekanoniczny generator PNG");
                }
                pos = (int)end;
            }
            if (!ended || count!=expected || !inf.finished()) throw new IOException("Niepełny PNG");
        } finally {
            inf.end();
        }
        boolean same = true;
        for (int y=0; y<n; y++) {
            int p = y*stride;
            if (pixels[p]!=0) throw new IOException("Filtr");
            for (int c=0; c<channels; c++)
                if (pixels[p+1+c]!=pixels[p+stride-channels+c]) same = false;
        }
        for (int i=1; i<stride; i++) if (pixels[i]!=pixels[expected-stride+i]) same = false;
        if (maps!=null) maps[index] = pixels;
        return same;
    }

    static JSONObject latestMaterialRow068(JSONArray history){
        for(int i=history.length()-1;i>=0;i--){
            JSONObject row=history.optJSONObject(i);
            if(row==null)continue;if(row.optBoolean("context_reset",false))break;
            if(!"assistant".equals(row.optString("role")))continue;
            JSONObject anchor=row.optJSONObject("anchor");
            if(anchor!=null&&"material".equals(anchor.optString("kind")))return row;
        }
        return null;
    }
    static File materialDirectory068(JSONObject row,File root)throws Exception{
        String id=row.optString("material_id");
        if(!id.matches("[0-9a-f-]{36}"))throw new IOException("Id");
        File dir=new File(root.getCanonicalFile(),id);
        if(!dir.isDirectory()||!dir.getCanonicalFile().equals(dir))throw new IOException("Katalog");
        return dir;
    }
    static void sameBasePreview068(JSONObject row,File previews,byte[] raw)throws Exception{
        String image=row.optString("image");
        if(!ChatMedia.validName(image)||!image.equals(ArtifactPhoto.sha(raw)+".png")||
            !Arrays.equals(raw,read(previews,image,CAP)))throw new IOException("Podgląd");
    }
    static String fingerprintKey068(File root,String id,String[] fingerprints)throws Exception{
        StringBuilder key=new StringBuilder(root.getCanonicalPath()).append('|').append(id);
        for(String hash:fingerprints){if(hash==null||!hash.matches("[a-f0-9]{64}"))throw new IOException("Niepełny odcisk");key.append('|').append(hash);}
        return key.toString();
    }
    /** Exact compressed bytes only. Validated by previous full read/scan on hit;
     * no stat-only identity and no retained decompressed map buffers. */
    static String fingerprintLatest068(JSONArray history,File root,File previews)throws Exception{
        JSONObject row=latestMaterialRow068(history);if(row==null)return null;
        File dir=materialDirectory068(row,root);String[] sums=new String[5];
        sums[4]=ArtifactPhoto.sha(read(dir,"report.json",65536));
        for(int i=0;i<4;i++){
            if(Thread.currentThread().isInterrupted())throw new java.io.InterruptedIOException();
            byte[] raw=read(dir,NAMES[i],CAP);if(i==0)sameBasePreview068(row,previews,raw);
            sums[i]=ArtifactPhoto.sha(raw);
        }
        return fingerprintKey068(root,dir.getName(),sums);
    }
    static Material readLatest(JSONArray history, File root, File previews, boolean retain) throws Exception {
        JSONObject row=latestMaterialRow068(history);if(row==null)return null;
        File dir=materialDirectory068(row,root);String id=dir.getName();
        byte[] rawReport = read(dir,"report.json",65536);
        JSONObject report = new JSONObject(new String(rawReport,StandardCharsets.UTF_8));
        JSONObject recipe = report.getJSONObject("recipe");
        Object dim = recipe.get("resolution");
        if (!(dim instanceof Integer)) throw new IOException("Rozdzielczość");
        int n = (Integer)dim;
        if (n!=256 && n!=512 && n!=1024) throw new IOException("Rozdzielczość");
        JSONArray names = report.getJSONArray("maps");
        if (names.length()!=4) throw new IOException("Mapy");
        Material material = new Material(n, recipe);
        material.id = id;
        if (retain) material.fingerprints[4] = ArtifactPhoto.sha(rawReport);
        for (int j=0; j<4; j++) {
            if (!NAMES[j].equals(names.getString(j))) throw new IOException("Mapy");
            byte[] raw = read(dir, NAMES[j], CAP);
            if(j==0)sameBasePreview068(row,previews,raw);
            if (scan(raw,n,j<2?3:1,retain?material.maps:null,j)) material.seams++;
            if (retain) material.fingerprints[j] = ArtifactPhoto.sha(raw);
        }
        return material;
    }

    static String latest(JSONArray history, File root, File previews) {
        try {
            Material material = readLatest(history, root, previews, false);
            if (material == null) return EMPTY;
            return "Materiał PBR "+material.n+" × "+material.n+": 4/4 map poprawnych strukturalnie, "+
                    material.seams+"/4 z identycznymi przeciwległymi krawędziami.\nOdczyt zapisanego wyniku; "+
                    "bez ponownego generowania. Nie oceniam automatycznie wyglądu ani działania materiału w silniku.";
        } catch (Exception e) {
            return INVALID;
        }
    }
}
