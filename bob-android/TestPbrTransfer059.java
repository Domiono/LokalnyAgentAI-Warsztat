package pl.localagent.ai;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.util.Arrays;
import java.util.HashSet;
import java.util.UUID;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import org.json.JSONArray;
import org.json.JSONObject;

/** Check both transferable files. Optional argument names a new directory for the PC roundtrip. */
public final class TestPbrTransfer059 {
    private static void ensure(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    private static void remove(File file)throws Exception {
        File[] children=file.listFiles();
        if(children!=null)for(File next:children)remove(next);
        Files.delete(file.toPath());
    }

    private static void reject(JSONObject anchor,File root)throws Exception {
        try {
            PbrTransfer059.archive(anchor,root);
            throw new AssertionError("altered material was exported");
        }catch(IOException expected) {
            // Refuse to pair an older sketch with altered material files.
        }
    }

    private static void check(byte[] archive,File dir)throws Exception {
        HashSet<String> names=new HashSet<>(Arrays.asList(
            "basecolor.png","normal.png","roughness.png","height.png","report.json"));
        try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(archive))) {
            ZipEntry entry;
            while((entry=zip.getNextEntry())!=null) {
                String name=entry.getName();
                ensure(names.remove(name),"unknown entry");
                byte[] raw=ArtifactPhoto.readBounded(zip,1024*1024);
                ensure(Arrays.equals(raw,Files.readAllBytes(new File(dir,name).toPath())),name);
            }
        }
        ensure(names.isEmpty(),"missing entry");
    }

    private static void test(File root,String[] args)throws Exception {
        JSONArray history=new JSONArray();
        File previews=new File(root,"previews");
        String request=PbrTransfer059.request("Przygotuj render ostatniego szkicu 3D z ostatnim materiałem PBR.");
        ensure("".equals(request),"local request");
        ensure(PbrTransfer059.request("Pokaż szkic 3D z ostatnim materiałem PBR")==null,"preview only");
        ensure(PbrTransfer059.request("Przygotuj render zdjęcia")==null,"unrelated");
        String file=PbrTransfer059.request("Przygotuj render szkicu 3D z PBR z pliku Material-PBR.zip");
        ensure(PbrTransfer059.prepare(history,root,previews,file).answer.equals(PbrTransfer059.ON_PC),"PC command");
        ensure(PbrTransfer059.prepare(history,root,previews,request).answer.equals(SketchPreview059.EMPTY),"no sketch");
        JSONObject draft=LocalBlender059.snapshot(TemplatePreset.parse("Wymodeluj lokalnie drewniana lawke 130x55x83 cm"));
        byte[] source=LocalBlender059.bytes(draft);
        history.put(new JSONObject().put("role","assistant").put("anchor",draft));
        ensure(PbrTransfer059.prepare(history,root,previews,request).answer.equals(PbrVerify054.EMPTY),"no material");
        File dir=new File(root,UUID.randomUUID().toString());
        int n=args.length>1?Integer.parseInt(args[1]):256;
        MaterialEngine.write(dir,MaterialChat059.parse(n+" #967550 szorstkość 65% skala 4 ziarno 17","wood"));
        String image=ChatMedia.save(previews,Files.readAllBytes(new File(dir,"basecolor.png").toPath()));
        history.put(new JSONObject().put("role","assistant").put("image",image)
                .put("anchor",new JSONObject().put("kind","material")).put("material_id",dir.getName()));
        SketchPreview059.Result result=PbrTransfer059.prepare(history,root,previews,request);
        if(n==1024) {
            ensure(result.anchor==null&&result.answer.equals(PbrTransfer059.TOO_BIG),"size limit");
            return;
        }
        ensure(result.image!=null&&result.answer.contains("wariant 3D z materiałem PBR „drewno”"),result.answer);
        JSONObject anchor=new JSONObject(result.anchor.toString());
        byte[] recipe=LocalBlender059.bytes(anchor);
        ensure(Arrays.equals(source,recipe),"identical recipe");
        ensure(!draft.has("pbr_transfer"),"original anchor");
        byte[] archive=PbrTransfer059.archive(anchor,root);
        check(archive,dir);
        if(args.length>0) {
            Path folder=Files.createDirectory(Paths.get(args[0]));
            Files.write(folder.resolve("recipe.json"),recipe,StandardOpenOption.CREATE_NEW);
            Files.write(folder.resolve("Material-PBR.zip"),archive,StandardOpenOption.CREATE_NEW);
        }
        System.out.println("Recipe "+recipe.length+" bytes SHA256 "+ArtifactPhoto.sha(recipe)+", ZIP "+archive.length+" bytes");
        JSONObject altered=new JSONObject(anchor.toString());
        altered.getJSONObject("pbr_transfer").put("id","../outside");
        reject(altered,root);
        JSONObject replaced=new JSONObject(anchor.toString());
        replaced.put("recipe",TemplatePreset.parse("Wymodeluj lokalnie drewnianą szafkę 80x40x85 cm"));
        ensure(!Arrays.equals(source,LocalBlender059.bytes(replaced)),"valid replacement recipe");
        reject(replaced,root);
        JSONObject legacy=new JSONObject(anchor.toString());
        legacy.getJSONObject("pbr_transfer").remove("recipe_sha256");
        ensure(Arrays.equals(source,LocalBlender059.bytes(legacy)),"legacy JSON remains usable");
        reject(legacy,root);
        JSONArray restored=new JSONArray(history.toString());
        restored.put(new JSONObject().put("role","assistant").put("anchor",legacy));
        SketchPreview059.Result fresh=PbrTransfer059.prepare(restored,root,previews,request);
        ensure(Arrays.equals(source,LocalBlender059.bytes(fresh.anchor)),"legacy draft can be paired again");
        check(PbrTransfer059.archive(new JSONObject(fresh.anchor.toString()),root),dir);
        ensure(!legacy.getJSONObject("pbr_transfer").has("recipe_sha256"),"original history untouched");
        restored.put(new JSONObject().put("role","assistant").put("anchor",fresh.anchor));
        String[] resize=SketchEdit059.request("Zmień szerokość szkicu 3D na 135 cm");
        SketchPreview059.Result resized=SketchEdit059.edit(restored,root,previews,resize);
        ensure(resized.anchor!=null&&!resized.anchor.has("pbr_transfer"),"edited sketch starts unpaired");
        reject(resized.anchor,root);
        check(PbrTransfer059.archive(fresh.anchor,root),dir);
        Path rough=new File(dir,"roughness.png").toPath();
        byte[] saved=Files.readAllBytes(rough);
        Files.write(rough,Files.readAllBytes(new File(dir,"height.png").toPath()));
        reject(anchor,root);
        Files.write(rough,saved);
        check(PbrTransfer059.archive(anchor,root),dir);
        Files.delete(rough);
        reject(anchor,root);
        ensure(PbrTransfer059.prepare(history,root,previews,request).answer.equals(PbrTransfer059.BAD_MAPS),"missing map");
        history.put(new JSONObject().put("role","assistant").put("context_reset",true));
        ensure(PbrTransfer059.prepare(history,root,previews,request).answer.equals(SketchPreview059.EMPTY),"reset");
    }

    public static void main(String[] args) throws Exception {
        Path tmp=Paths.get("Dalvik".equals(System.getProperty("java.vm.name"))?
                "/data/local/tmp":System.getProperty("java.io.tmpdir"));
        File root=Files.createTempDirectory(tmp,"bob-transfer-").toFile();
        try{test(root,args);}finally{remove(root);}
        System.out.println("PASS: verified Android recipe and four-map ZIP, integrity, reset, no project mutations");
    }
}
