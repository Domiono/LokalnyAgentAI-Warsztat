package pl.localagent.ai;

import java.io.File;
import java.io.InterruptedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import org.json.JSONArray;
import org.json.JSONObject;

/** Orthographic occlusion and preserving a usable local recipe after preview. */
public final class TestSketch059 {
    private static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    private static void depth() throws Exception {
        JSONObject recipe=TemplatePreset.parse("Wymodeluj szafkę");
        JSONArray layers=new JSONArray();
        for(int i=0;i<2;i++) {
            JSONObject part=recipe.getJSONArray("parts").getJSONObject(i);
            JSONObject m=recipe.getJSONArray("materials").getJSONObject(i);
            m.put("color",CreativeTemplates.vec(1-i,0,i)).put("texture","solid").put("metallic",0);
            part.put("material",m.getString("id")).put("position",CreativeTemplates.vec(0,.4*i-.2,.3))
                    .put("size",CreativeTemplates.vec(.4,.2,.5));
            layers.put(part);
        }
        recipe.put("parts",layers);
        for(int near:new int[]{0,2}) {
            byte[] blob=SketchRenderer059.render(recipe,near==0?"front":"back");
            PngAlpha056.Decoded image=PngAlpha056.decode(blob);
            check(image.w==320&&image.h==320&&image.ch==3,"preview dimensions");
            int p=3*(image.w*(image.h/2)+image.w/2);
            check((image.pixels[p+near]&255)-(image.pixels[p+2-near]&255)>80,"occlusion");
        }
        Thread.currentThread().interrupt();
        try{
            SketchRenderer059.render(recipe,"studio");
            throw new AssertionError("ignored interruption");
        }catch(InterruptedIOException stopped) {
            check(Thread.currentThread().isInterrupted(),"interrupt flag");
        }finally{Thread.interrupted();}
    }

    public static void main(String[] args) throws Exception {
        check(SketchPreview059.request("Pokaż ostatni szkic 3D")==0,"studio");
        check(SketchPreview059.request("Wyświetl  szkic 3D z lewej strony!")==3,"left");
        check(SketchPreview059.request("Pokaż mi ostatni szkic 3D z góry.")==5,"top");
        for(String text:new String[]{"Wygeneruj szkic 3D","Pokaż ostatni model 3D","Pokaż szkic",
                "Pokaż szkic 3D i zapisz","Pokaż szkic 3D z dołu"})
            check(SketchPreview059.request(text)<0,text);
        depth();
        Path tmp=Paths.get("Dalvik".equals(System.getProperty("java.vm.name"))?
                "/data/local/tmp":System.getProperty("java.io.tmpdir"));
        File root=Files.createTempDirectory(tmp,"bob-sketch-qa-").toFile();
        try{
            JSONArray history=new JSONArray();
            check(SketchPreview059.preview(history,root,0).answer.equals(SketchPreview059.EMPTY),"empty");
            JSONObject recipe=TemplatePreset.parse("Wymodeluj lokalnie ławkę 2x0,6x0,8 m");
            JSONObject anchor=LocalBlender059.snapshot(recipe);
            history.put(new JSONObject().put("role","assistant").put("anchor",anchor));
            history.put(new JSONObject().put("role","user").put("content","Pokaż szkic 3D"));
            SketchPreview059.Result result=SketchPreview059.preview(history,root,0);
            check(result.image!=null&&result.answer.contains("Szkic 3D z ukosa"),"sketch");
            check(java.util.Arrays.equals(LocalBlender059.bytes(result.anchor),LocalBlender059.bytes(anchor)),"recipe");
            check(result.image.equals(SketchPreview059.preview(history,root,0).image),"repeat");
            check(root.listFiles().length==1,"one preview");
            history.put(new JSONObject().put("role","assistant").put("anchor",
                    new JSONObject().put("kind","local_blender").put("recipe",new JSONObject())));
            check(SketchPreview059.preview(history,root,0).answer.equals(SketchPreview059.INVALID),"stale draft");
            history.put(new JSONObject().put("role","assistant").put("context_reset",true));
            check(SketchPreview059.latest(history)==null,"context reset");
        }finally{
            File[] files=root.listFiles();
            if(files!=null)for(File file:files)Files.delete(file.toPath());
            Files.delete(root.toPath());
        }
        System.out.println("PASS: sketch directions, depth, interruption, retained recipe and context reset");
    }
}
