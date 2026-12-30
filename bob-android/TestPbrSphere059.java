package pl.localagent.ai;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.UUID;
import org.json.JSONArray;
import org.json.JSONObject;

public final class TestPbrSphere059 {
    static void ensure(boolean ok, String label) {
        if (!ok) throw new AssertionError(label);
    }

    static int brightness(PngAlpha056.Decoded image, int x) {
        int sum = 0;
        for (int y=74; y<146; y++)
            for (int i=x-25; i<x+25; i++) sum += image.pixels[3*(y*image.w+i)+1]&255;
        return sum;
    }

    static void remove(File root) throws Exception {
        File[] children = root.listFiles();
        if (children!=null) for (File f : children) remove(f);
        Files.delete(root.toPath());
    }

    public static void main(String[] args) throws Exception {
        ensure("lewej".equals(PbrSphere059.request("Pokaż ostatni materiał PBR na kuli")), "left");
        ensure("prawej".equals(PbrSphere059.request("Pokaz teksture na sferze ze swiatlem z prawej!")), "right");
        ensure(PbrSphere059.request("Pokaż materiał PBR na kuli i wyślij")==null, "ambiguous");
        Path tmp = Paths.get("Dalvik".equals(System.getProperty("java.vm.name")) ?
                "/data/local/tmp" : System.getProperty("java.io.tmpdir"));
        File root = Files.createTempDirectory(tmp, "bob-pbr-qa-").toFile();
        try {
            File dir = new File(root, UUID.randomUUID().toString());
            File previews = new File(root, "preview");
            JSONArray history = new JSONArray();
            ensure(PbrSphere059.preview(history,root,previews,"lewej").image==null, "empty");
            MaterialEngine.write(dir, MaterialProtocol.preset("metal",256,42));
            String image = ChatMedia.save(previews, Files.readAllBytes(new File(dir,"basecolor.png").toPath()));
            JSONObject entry = new JSONObject().put("role","assistant").put("image",image)
                    .put("anchor",new JSONObject().put("kind","material")).put("material_id",dir.getName());
            history.put(entry);
            ensure(PbrVerify054.latest(history,root,previews).contains("4/4"), "verified");
            for (String side : new String[]{"lewej","prawej"}) {
                PbrSphere059.Preview result = PbrSphere059.preview(new JSONArray(history.toString()),root,previews,side);
                ensure(result.answer.contains("Światło z "+side) && result.image!=null, side+" saved");
                PngAlpha056.Decoded p = PngAlpha056.decode(Files.readAllBytes(new File(previews,result.image).toPath()));
                ensure(p.w==320 && p.h==320 && p.ch==3, "size");
                int direction = side.equals("lewej")?1:-1;
                ensure((brightness(p,80)-brightness(p,240))*direction>20*72*50, "highlight");
                ensure(dir.list().length==5 && root.list().length==2, "no regeneration");
            }
            Path normal = new File(dir,"normal.png").toPath();
            byte[] data = Files.readAllBytes(normal);
            data[data.length-1] ^= 1;
            Files.write(normal, data);
            PbrSphere059.Preview bad = PbrSphere059.preview(history,root,previews,"lewej");
            ensure(bad.image==null && PbrVerify054.INVALID.equals(bad.answer), "corruption");
            history.put(new JSONObject().put("context_reset", true));
            ensure(PbrVerify054.EMPTY.equals(PbrVerify054.latest(history,root,previews)), "reset");
        } finally {
            remove(root);
        }
        System.out.println("PASS: PBR preview using saved files, two light positions, corrupted file, reset");
    }
}
