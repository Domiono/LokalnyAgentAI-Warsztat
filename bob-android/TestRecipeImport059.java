package pl.localagent.ai;

import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

public final class TestRecipeImport059 {
    static void ensure(boolean ok, String label) {
        if (!ok) throw new AssertionError(label);
    }

    static JSONObject read(byte[] raw) throws Exception {
        return RecipeImport059.read(new ByteArrayInputStream(raw));
    }

    static void reject(byte[] raw) throws Exception {
        boolean bad = false;
        try { read(raw); } catch (Exception expected) { bad = true; }
        ensure(bad,"invalid recipe accepted");
    }

    public static void main(String[] args) throws Exception {
        String path = RecipeImport059.request("Wczytaj receptę 3D z pliku modele/Ławka 2.json");
        ensure("modele/Ławka 2.json".equals(path) && RecipeImport059.validPath(path), "project file");
        ensure("Model.JSON".equals(RecipeImport059.request("Otworz szkic 3D \"Model.JSON\".")), "quoted");
        ensure(RecipeImport059.request("Pokaż ostatni model 3D")==null, "other route");
        for (String bad : new String[]{"../out.json","hidden/.foo.json","a//b.json","a/b/c/d/e/f/g/h/i.json",
                "C:/file.json","https://example.net/x.json","x.py","/root.json",""}) {
            ensure(!RecipeImport059.validPath(bad), bad);
        }

        JSONObject recipe = TemplatePreset.parse("Wymodeluj drewnianą ławkę");
        byte[] raw = LocalBlender059.bytes(LocalBlender059.snapshot(recipe));
        String text = new String(raw, StandardCharsets.UTF_8);
        JSONObject restored = read(("\ufeff"+text).getBytes(StandardCharsets.UTF_8));
        ensure(RecipeImport059.describe(restored).contains("Wczytałem lokalną receptę 3D"),"description");
        ensure(restored.getJSONArray("parts").length()==recipe.getJSONArray("parts").length(), "parts");
        reject(new byte[]{(byte)0xff});
        reject(new byte[LocalBlender059.CAP+1]);
        for (String bad : new String[]{text+"true","//bad\n"+text,"{\"name\":\"duplicate\","+text.substring(1),
                "{\"script\":\"unused\","+text.substring(1),
                text.replace("\"secondary\"", "\"PRIMARY\""), text.replace("\"secondary\"", "1")}) {
            reject(bad.getBytes(StandardCharsets.UTF_8));
        }
        // A numeric reference must not silently match a string ID via JSONObject.getString.
        JSONObject numeric = read(raw);
        numeric.getJSONArray("materials").getJSONObject(1).put("id","1");
        for (int i=0; i<numeric.getJSONArray("parts").length(); i++) {
            JSONObject part = numeric.getJSONArray("parts").getJSONObject(i);
            if ("secondary".equals(part.get("material"))) part.put("material",1);
        }
        reject(numeric.toString().getBytes(StandardCharsets.UTF_8));
        System.out.println("PASS: recipe JSON import, UTF-8, duplicate keys, guarded paths, typed material IDs");
    }
}
