package pl.localagent.ai;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Arrays;
import java.util.UUID;
import org.json.JSONArray;
import org.json.JSONObject;

/** Material index, linear to sRGB, explicit overrides and map roundtrip. */
public final class TestSketchMaterial059 {
    private static void ensure(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    private static void remove(File file)throws Exception {
        File[] children=file.listFiles();
        if(children!=null)for(File next:children)remove(next);
        Files.delete(file.toPath());
    }

    private static void reject(JSONArray history,String index,String controls,String expected)throws Exception {
        try {
            SketchMaterial059.recipe(history,new String[]{index,controls});
            throw new AssertionError("Unexpected recipe "+index+" "+controls);
        }catch(MaterialChat059.Invalid e) {
            if(expected!=null)ensure(expected.equals(e.getMessage()),e.getMessage());
        }
    }

    private static void test(File root)throws Exception {
        JSONArray history=new JSONArray();
        reject(history,"1","",SketchPreview059.EMPTY);
        for(String text:new String[]{"Stwórz teksturę PBR metalu","Pokaż ostatni materiał PBR na szkicu 3D",
                                     "Zmień materiał szkicu 3D na drewno","Zrób zdjęcie szkicu 3D"})
            ensure(SketchMaterial059.request(text)==null,"unrelated command");
        JSONObject draft=LocalBlender059.snapshot(TemplatePreset.parse("Wymodeluj drewnianą zieloną latarnię"));
        byte[] source=LocalBlender059.bytes(draft);
        history.put(new JSONObject().put("role","assistant").put("anchor",draft));
        String[] main=SketchMaterial059.request("Stwórz mi materiał PBR dla szkicu 3D.");
        JSONObject recipe=SketchMaterial059.recipe(history,main);
        ensure(MaterialChat059.describe(recipe).contains("„drewno” 256×256. Kolor #45AA6F, szorstkość 72%, skala 3, ziarno 1234."),"main colour");
        String[] next=SketchMaterial059.request("Przygotuj teksturę PBR z drugiego materiału ostatniego szkicu 3D!");
        JSONObject metal=SketchMaterial059.recipe(history,next);
        ensure(MaterialChat059.describe(metal).contains("„metal” 256×256. Kolor #76797C, szorstkość 45%"),"secondary");
        ensure(SketchMaterial059.note(next).contains("materiał nr 2"),"selected index");
        String[] third=SketchMaterial059.request("Wygeneruj mapy PBR z materiału nr 3 szkicu 3D 1024");
        ensure(Arrays.equals(third,new String[]{"3","1024"}),"numeric material");
        reject(history,"0","",SketchMaterial059.MISSING);
        reject(history,"3","",SketchMaterial059.SOLID);
        reject(history,"4","",SketchMaterial059.MISSING);
        for(String value:new String[]{"metal","kolor zielony i kolor czarny","własny napis","4k","256x512","skala 20"})
            reject(history,"1",value,null);
        File dir=new File(root,UUID.randomUUID().toString()),previews=new File(root,"previews");
        MaterialEngine.write(dir,recipe);
        String image=ChatMedia.save(previews,Files.readAllBytes(new File(dir,"basecolor.png").toPath()));
        history.put(new JSONObject().put("role","assistant").put("image",image)
                .put("anchor",new JSONObject().put("kind","material")).put("material_id",dir.getName()));
        JSONObject verified=MaterialChat059.verified(history,root,previews);
        ensure(MaterialChat059.describe(verified).equals(MaterialChat059.describe(recipe)),"saved maps");
        ensure(Arrays.equals(source,LocalBlender059.bytes(draft)),"unchanged source");
        JSONObject custom=new JSONObject(draft.toString());
        custom.getJSONObject("recipe").getJSONArray("materials").getJSONObject(0).put("roughness",.08);
        history.put(new JSONObject().put("role","assistant").put("anchor",custom));
        reject(history,"1","",SketchMaterial059.ROUGH);
        String[] controls=SketchMaterial059.request(
            "Zrób teksturę PBR do szkicu 3D, kolor #A517B6, szorstkość 28%, skala 5, ziarno 17 i 512 px");
        JSONObject adjusted=SketchMaterial059.recipe(history,controls);
        ensure(MaterialChat059.describe(adjusted).contains(
            "512×512. Kolor #A517B6, szorstkość 28%, skala 5, ziarno 17."),"controls");
        custom.getJSONObject("recipe").put("unexpected",1);
        reject(history,"1","",SketchPreview059.INVALID);
        history.put(new JSONObject().put("role","assistant").put("context_reset",true));
        reject(history,"1","",SketchPreview059.EMPTY);
    }

    public static void main(String[] args) throws Exception {
        Path tmp=Paths.get("Dalvik".equals(System.getProperty("java.vm.name"))?
                "/data/local/tmp":System.getProperty("java.io.tmpdir"));
        File root=Files.createTempDirectory(tmp,"bob-sketch-material-").toFile();
        try{test(root);}finally{remove(root);}
        System.out.println("PASS: PBR from numbered sketch material, sRGB, roughness, saved maps, unchanged source, reset");
    }
}
