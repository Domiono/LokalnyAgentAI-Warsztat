package pl.localagent.ai;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.UUID;
import org.json.JSONArray;
import org.json.JSONObject;

public final class TestMaterialChat059 {
    static void ensure(boolean ok, String label) {
        if (!ok) throw new AssertionError(label);
    }

    private static void remove(File node) throws Exception {
        File[] children = node.listFiles();
        if (children!=null) for (File child : children) remove(child);
        Files.delete(node.toPath());
    }

    public static void main(String[] args) throws Exception {
        JSONObject recipe = MaterialChat059.parse("Zrób materiał PBR drewna 256, kolor #8C552D, "
                +"szorstkość 0,65, skala 4, ziarno 1024","wood");
        ensure(MaterialChat059.describe(recipe).contains("Wygenerowałem cztery mapy materiału PBR „drewno” 256×256."),
                "saved material confirmation");
        ensure(MaterialChat059.describe(recipe).contains("256×256. Kolor #8C552D, szorstkość 65%, skala 4, ziarno 1024"),"parameters");
        JSONObject named = MaterialChat059.parse("Wygeneruj teksturę w kolorze brązowym o szorstkości 45%, "
                +"skali 2, ziarnie 11 i rozdzielczości 512x512 px","stone");
        ensure(MaterialChat059.describe(named).contains("512×512. Kolor #87502F, szorstkość 45%, skala 2, ziarno 11"),"names");
        ensure(MaterialChat059.parse("ziarno 256","metal").getInt("resolution")==512,"seed separate from resolution");
        ensure(MaterialChat059.describe(MaterialChat059.parse("szorstkość 100%","fabric")).contains("100%"),"roughness");
        ensure(MaterialChat059.change("Zmień kolor materiału w pliku shader.gd")==null, "unrelated code");
        for (String value : new String[]{"kolor #abc","kolor lazurowy","skala 0","skala 2.5","skala 9",
                "szorstkość 0,09","szorstkość 200%","szorstkość 2","seed -1","ziarno 2147483648",
                "kolor #123456 #001122","seed 1 ziarno 2","256 512","tekstura 512x256","4K","rozdzielczość 2048"}) {
            boolean refused = false;
            try { MaterialChat059.parse(value,"brick"); }
            catch (MaterialChat059.Invalid expected) { refused = true; }
            ensure(refused,value);
        }
        Path tmp = Paths.get("Dalvik".equals(System.getProperty("java.vm.name")) ?
                "/data/local/tmp" : System.getProperty("java.io.tmpdir"));
        File root = Files.createTempDirectory(tmp,"bob-material-edit-").toFile();
        try {
            File dir = new File(root,UUID.randomUUID().toString()), previews = new File(root,"previews");
            MaterialEngine.write(dir,recipe);
            String image = ChatMedia.save(previews,Files.readAllBytes(new File(dir,"basecolor.png").toPath()));
            JSONArray history = new JSONArray();
            history.put(new JSONObject().put("role","assistant").put("image",image)
                    .put("anchor",new JSONObject().put("kind","material")).put("material_id",dir.getName()));
            history.put(new JSONObject().put("role","assistant").put("content","podgląd"));
            String[] edit = MaterialChat059.change("Zmień kolor ostatniej tekstury na #123456.");
            JSONObject color = MaterialChat059.revise(history,root,previews,edit);
            ensure(MaterialChat059.describe(color).contains("256×256. Kolor #123456, szorstkość 65%, skala 4, ziarno 1024"),"new color");
            JSONObject resize = MaterialChat059.revise(history,root,previews,new String[]{"resolution","512"});
            ensure(MaterialChat059.describe(resize).contains("512×512. Kolor #8C552D, szorstkość 65%, skala 4, ziarno 1024"),"resize");
            Files.delete(new File(dir,"normal.png").toPath());
            boolean invalid = false;
            try { MaterialChat059.revise(history,root,previews,edit); }
            catch (MaterialChat059.Invalid expected) { invalid = true; }
            ensure(invalid,"missing data");
        } finally {
            remove(root);
        }
        System.out.println("PASS: typed PBR controls, conflicting inputs, stored map revision and missing source");
    }
}
