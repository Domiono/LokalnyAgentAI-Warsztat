package pl.localagent.ai;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Arrays;
import java.util.UUID;
import org.json.JSONArray;
import org.json.JSONObject;

/** Stored PBR sets must remain independent from the local Blender recipe. */
public final class TestSketchMap059 {
    private static void ensure(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    private static void remove(File file)throws Exception {
        File[] children=file.listFiles();
        if(children!=null)for(File next:children)remove(next);
        Files.delete(file.toPath());
    }

    private static void verify(File root) throws Exception {
        File dir=new File(root,UUID.randomUUID().toString()),previews=new File(root,"previews");
        JSONArray history=new JSONArray();
        ensure(SketchMap059.preview(history,root,previews,0).answer.equals(SketchPreview059.EMPTY),"no sketch");
        JSONObject recipe=TemplatePreset.parse("Wymodeluj stołek");
        JSONObject initial=LocalBlender059.snapshot(recipe);
        byte[] source=LocalBlender059.bytes(initial);
        history.put(new JSONObject().put("role","assistant").put("anchor",initial));
        ensure(SketchMap059.preview(history,root,previews,0).answer.equals(PbrVerify054.EMPTY),"no maps");
        MaterialEngine.write(dir,MaterialProtocol.preset("metal",256,42));
        String image=ChatMedia.save(previews,Files.readAllBytes(new File(dir,"basecolor.png").toPath()));
        history.put(new JSONObject().put("role","assistant").put("image",image)
                .put("anchor",new JSONObject().put("kind","material")).put("material_id",dir.getName()));
        SketchPreview059.Result result=SketchMap059.preview(history,root,previews,0);
        ensure(result.image!=null&&result.answer.contains("Na szkicu z ukosa widzisz materiał PBR „metal”"),"preview");
        ensure("sketch_pbr".equals(result.anchor.getString("kind")),"preview only");
        history.put(new JSONObject().put("role","assistant").put("image",result.image).put("anchor",result.anchor));
        ensure(Arrays.equals(source,LocalBlender059.bytes(SketchPreview059.latest(history))),"retained recipe");
        ensure(result.image.equals(SketchMap059.preview(history,root,previews,0).image),"reused preview");
        ensure(previews.listFiles().length==2,"no duplicate");
        PbrVerify054.Material material=PbrVerify054.readLatest(history,root,previews,true);
        byte[] baseline=SketchRenderer059.render(recipe,"studio",new SketchMap059.Surface(material));
        for(int i=0;i<4;i++) {
            byte[] data=material.maps[i];
            material.maps[i]=new byte[data.length];
            byte[] changed=SketchRenderer059.render(recipe,"studio",new SketchMap059.Surface(material));
            ensure(!Arrays.equals(changed,baseline),"map influence "+i);
            material.maps[i]=data;
        }
        Thread.currentThread().interrupt();
        try {
            ensure(SketchMap059.preview(history,root,previews,0).answer.contains("Anulowano"),"interrupted");
        }finally{Thread.interrupted();}
        Files.delete(new File(dir,"normal.png").toPath());
        ensure(SketchMap059.preview(history,root,previews,0).answer.equals(PbrVerify054.INVALID),"missing");
        history.put(new JSONObject().put("role","assistant").put("context_reset",true));
        ensure(SketchMap059.preview(history,root,previews,0).answer.equals(SketchPreview059.EMPTY),"reset");
    }

    public static void main(String[] args) throws Exception {
        ensure(SketchMap059.request("Pokaż ostatni szkic 3D z materiałem PBR")==0,"studio");
        ensure(SketchMap059.request("Wyświetl  materiał PBR na ostatnim szkicu 3D z przodu!")==1,"front");
        ensure(SketchMap059.request("Pokaż mi ostatni materiał PBR na szkicu 3D z prawej strony")==4,"right");
        for(String text:new String[]{"Pokaż materiał PBR na kuli","Pokaż szkic 3D z prawej",
                "Zapisz szkic 3D z materiałem PBR","Pokaż materiał PBR na szkicu 3D i zapisz"})
            ensure(SketchMap059.request(text)<0,text);
        Path tmp=Paths.get("Dalvik".equals(System.getProperty("java.vm.name"))?
                "/data/local/tmp":System.getProperty("java.io.tmpdir"));
        File root=Files.createTempDirectory(tmp,"bob-sketch-map-").toFile();
        try{verify(root);}finally{remove(root);}
        System.out.println("PASS: verified PBR sketch, four map contributions, source, cancellation, corruption, reset");
    }
}
