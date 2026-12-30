package pl.localagent.ai;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Arrays;
import java.util.UUID;
import org.json.JSONArray;
import org.json.JSONObject;

/** Parametric reconstruction, protected custom parts and verified material colour transfer. */
public final class TestSketchEdit059 {
    private static void ensure(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    private static void remove(File file)throws Exception {
        File[] children=file.listFiles();
        if(children!=null)for(File next:children)remove(next);
        Files.delete(file.toPath());
    }

    private static JSONObject revise(JSONObject recipe,String text) throws Exception {
        String[] update=SketchEdit059.request(text);
        return CreativeTemplates.expand(SketchEdit059.revise(recipe,update,null,null,null));
    }

    private static void reject(JSONObject recipe,String text,String expected) throws Exception {
        try {
            revise(recipe,text);
            throw new AssertionError("Unexpected revision "+text);
        }catch(MaterialChat059.Invalid e) {
            ensure(expected.equals(e.getMessage()),text);
        }
    }

    private static void templates() throws Exception {
        for(String kind:new String[]{"ławkę","stołek","stół","skrzynię","donicę","słupek","latarnię",
                                     "ogrodzenie","szafkę"}) {
            for(String suffix:new String[]{""," 12x12x15 cm"," 12x5x8 m"}) {
                JSONObject original=TemplatePreset.parse("Wymodeluj "+kind+suffix);
                String saved=original.toString();
                JSONObject recipe=revise(original,"Zmień wymiary szkicu 3D na 135x52x70 cm");
                ensure(original.getJSONArray("materials").toString().equals(recipe.getJSONArray("materials").toString()),
                        "materials retained "+kind);
                ensure(saved.equals(original.toString()),"original retained "+kind);
                if(suffix.isEmpty()) {
                    recipe=revise(recipe,"Ustaw mi szerokość ostatniego szkicu 3D na 1275 mm");
                    recipe=revise(recipe,"Ustaw głębokość szkicu 3D na 0,633 m");
                    recipe=revise(recipe,"Ustaw wysokość szkicu 3D na 75,85 cm");
                    JSONObject spec=SketchEdit059.specification(recipe);
                    ensure(spec.getDouble("width")==1.275&&spec.getDouble("depth")==.633
                            &&spec.getDouble("height")==.7585,kind);
                }
            }
        }
        JSONObject custom=TemplatePreset.parse("Wymodeluj szafkę");
        custom.getJSONArray("parts").getJSONObject(0).put("rotation",CreativeTemplates.vec(0,0,15));
        reject(custom,"Zmień kolor szkicu 3D na czarny",SketchEdit059.CUSTOM);
        JSONObject original=TemplatePreset.parse("Wymodeluj zieloną ławkę");
        reject(original,"Zmień kolor szkicu 3D na zielony",SketchEdit059.SAME);
        reject(original,"Zmień materiał szkicu 3D na szkło",SketchEdit059.BAD_SURFACE);
        for(String value:new String[]{"wymiary szkicu 3D na 2x3m","wysokość szkicu 3D na 14 cm",
                "głębokość szkicu 3D na 6m","szerokość szkicu 3D na 1 m 2 m"})
            reject(original,"Zmień "+value,SketchEdit059.BAD_SIZE);
        ensure(SketchEdit059.request("Zmień kolor ostatniego materiału PBR na niebieski")==null,"PBR edit");
        ensure(SketchEdit059.request("Zmień kolor w CSS na zielony")==null,"unrelated code");
        JSONObject metal=revise(original,"Zmień materiał szkicu 3D na metal");
        ensure(metal.getJSONArray("materials").getJSONObject(0).getDouble("metallic")==.65,"metal");
        JSONObject fabric=revise(metal,"Zmień materiał szkicu 3D na tkaninę");
        ensure(fabric.getJSONArray("materials").getJSONObject(0).getDouble("metallic")==0,"fabric");
    }

    private static void copyColor(File root) throws Exception {
        File dir=new File(root,UUID.randomUUID().toString()),previews=new File(root,"previews");
        JSONArray history=new JSONArray();
        String[] update=SketchEdit059.request("Użyj koloru ostatniego materiału PBR do szkicu 3D");
        ensure(SketchEdit059.edit(history,root,previews,update).answer.equals(SketchPreview059.EMPTY),"no sketch");
        JSONObject initial=LocalBlender059.snapshot(TemplatePreset.parse("Wymodeluj metalowy stół"));
        byte[] source=LocalBlender059.bytes(initial);
        history.put(new JSONObject().put("role","assistant").put("anchor",initial));
        ensure(SketchEdit059.edit(history,root,previews,update).answer.equals(MaterialChat059.NO_MATERIAL),"empty PBR");
        MaterialEngine.write(dir,MaterialChat059.parse("256 #aa6134 szorstkość 45% skala 4 ziarno 512","wood"));
        String image=ChatMedia.save(previews,Files.readAllBytes(new File(dir,"basecolor.png").toPath()));
        history.put(new JSONObject().put("role","assistant").put("image",image)
                .put("anchor",new JSONObject().put("kind","material")).put("material_id",dir.getName()));
        SketchPreview059.Result result=SketchEdit059.edit(history,root,previews,update);
        ensure(result.image!=null&&result.answer.contains("Metal, kolor bazowy #AA6134"),"transfer");
        ensure(Arrays.equals(source,LocalBlender059.bytes(initial)),"unchanged source");
        ensure(!Arrays.equals(source,LocalBlender059.bytes(result.anchor)),"distinct recipe");
        history.put(new JSONObject().put("role","assistant").put("anchor",result.anchor));
        ensure(SketchEdit059.edit(history,root,previews,update).answer.equals(SketchEdit059.SAME),"unchanged");
        String[] color=SketchEdit059.request("Ustaw barwę szkicu 3D na #090AFF.");
        ensure(SketchEdit059.edit(history,root,previews,color).answer.contains("#090AFF"),"sRGB");
        Files.delete(new File(dir,"normal.png").toPath());
        ensure(SketchEdit059.edit(history,root,previews,update).answer.equals(MaterialChat059.NO_MATERIAL),"missing");
        history.put(new JSONObject().put("role","assistant").put("context_reset",true));
        ensure(SketchEdit059.edit(history,root,previews,update).answer.equals(SketchPreview059.EMPTY),"reset");
    }

    public static void main(String[] args) throws Exception {
        templates();
        Path tmp=Paths.get("Dalvik".equals(System.getProperty("java.vm.name"))?
                "/data/local/tmp":System.getProperty("java.io.tmpdir"));
        File root=Files.createTempDirectory(tmp,"bob-sketch-edit-").toFile();
        try{copyColor(root);}finally{remove(root);}
        System.out.println("PASS: sketch revisions, 27 template cases, custom parts, prior recipe, PBR verification and reset");
    }
}
