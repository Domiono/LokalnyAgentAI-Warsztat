package pl.localagent.ai;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Arrays;
import org.json.JSONArray;
import org.json.JSONObject;

/** Undo and redo retain recipe bytes across repeated previews, branches and serialisation. */
public final class TestSketchHistory059 {
    private static void ensure(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    private static void remove(File file)throws Exception {
        File[] children=file.listFiles();
        if(children!=null)for(File next:children)remove(next);
        Files.delete(file.toPath());
    }

    private static JSONObject add(JSONArray history,JSONObject draft)throws Exception {
        history.put(new JSONObject().put("role","assistant").put("anchor",draft));
        return draft;
    }

    private static JSONObject edit(JSONArray history,File previews,String text)throws Exception {
        SketchPreview059.Result result=SketchEdit059.edit(history,null,previews,SketchEdit059.request(text));
        ensure(result.image!=null&&result.anchor!=null,"edit "+text+" "+result.answer);
        return add(history,result.anchor);
    }

    private static JSONObject step(JSONArray history,File previews,String op,String expected)throws Exception {
        SketchPreview059.Result result=SketchHistory059.handle(new JSONArray(history.toString()),previews,op);
        ensure(result.answer.contains(expected),op+" "+result.answer);
        if(expected.startsWith("Cofnąłem")||expected.startsWith("Ponowiłem")) {
            ensure(result.image!=null&&result.anchor!=null,"missing "+op);
            return add(history,result.anchor);
        }
        ensure(result.image==null&&result.anchor==null,"unexpected image or mutation");
        return null;
    }

    private static void commands()throws Exception {
        for(String[] pair:new String[][]{
            {" Cofnij ostatnią zmianę szkicu 3D.","undo"},{"Przywróć poprzednią wersję szkicu 3D","undo"},
            {"Ponów  zmianę szkicu 3D!","redo"},{"Przywróć cofniętą zmianę szkicu 3D","redo"},
            {"Porównaj szkic 3D z poprzednią wersją","diff"},{"Co się zmieniło w szkicu 3D?","diff"}})
            ensure(pair[1].equals(SketchHistory059.request(pair[0])),pair[0]);
        for(String text:new String[]{"Cofnij","Przywróć poprzednią wersję pliku","Porównaj zdjęcia",
                "Nie cofaj zmiany szkicu 3D","Cofnij ostatnią zmianę w aplikacji"})
            ensure(SketchHistory059.request(text)==null,"unrelated command");
        JSONObject old=TemplatePreset.parse("Wymodeluj drewnianą ławkę 80x40x85 cm");
        JSONObject spec=SketchEdit059.specification(old);
        for(String[] row:new String[][]{
            {"szerokosc","92,5 cm","Szerokość zmieniła się z 80 cm na 92,5 cm."},
            {"glebokosc","0,6 m","Głębokość zmieniła się z 40 cm na 60 cm."},
            {"wysokosc","962 mm","Wysokość zmieniła się z 85 cm na 96,2 cm."},
            {"wymiary","120x55x97 cm","Wymiary zmieniły się z 80 × 40 × 85 cm na 120 × 55 × 97 cm."},
            {"kolor","#82818b","obecny to #82818B."},{"material","metal","Poprzedni materiał to drewno, obecny to metal."}}) {
            JSONObject after=SketchEdit059.revise(old,row,null,null,null);
            ensure(SketchEdit059.difference(spec,after).contains(row[2]),row[0]);
        }
        try {
            SketchEdit059.difference(spec,new JSONObject(spec.toString()).put("width",1.3).put("surface","metal"));
            throw new AssertionError("unrelated changes");
        }catch(MaterialChat059.Invalid expected) {
            ensure(expected.getMessage().equals(SketchPreview059.INVALID),"unrelated changes");
        }
    }

    private static void history(File previews)throws Exception {
        JSONArray h=new JSONArray();
        step(h,previews,"undo",SketchPreview059.EMPTY);
        JSONObject original=add(h,LocalBlender059.snapshot(TemplatePreset.parse("Wymodeluj drewnianą szafkę 80x40x85 cm")));
        byte[] source=LocalBlender059.bytes(original);
        step(h,previews,"undo",SketchHistory059.MISSING);
        JSONObject first=edit(h,previews,"Ustaw szerokość szkicu 3D na 925 mm");
        ensure(first.getString("previous_sketch").equals(LocalBlender059.revision(original)),"parent link");
        step(h,previews,"diff","80 cm na 92,5 cm.");
        JSONObject second=edit(h,previews,"Zmień materiał szkicu 3D na metal");
        ensure(second.getString("previous_sketch").equals(LocalBlender059.revision(first)),"second link");
        JSONObject b=step(h,previews,"undo","Cofnąłem zmianę szkicu 3D. Szafka 92,5 × 40 × 85 cm. Drewno");
        ensure(Arrays.equals(LocalBlender059.bytes(first),LocalBlender059.bytes(b)),"first retained");
        JSONObject a=step(h,previews,"undo","Cofnąłem zmianę szkicu 3D. Szafka 80 × 40 × 85 cm. Drewno");
        ensure(Arrays.equals(source,LocalBlender059.bytes(a)),"original retained");
        JSONObject again=add(h,SketchPreview059.preview(h,previews,2).anchor);
        ensure(again.getString("next_sketch").equals(LocalBlender059.revision(first)),"after preview");
        step(h,previews,"redo","Ponowiłem zmianę szkicu 3D. Szafka 92,5 × 40 × 85 cm. Drewno");
        JSONObject c=step(h,previews,"redo","Ponowiłem zmianę szkicu 3D. Szafka 92,5 × 40 × 85 cm. Metal");
        ensure(Arrays.equals(LocalBlender059.bytes(second),LocalBlender059.bytes(c)),"second retained");
        step(h,previews,"redo",SketchHistory059.NO_REDO);
        JSONObject similar=edit(h,previews,"Zmień materiał szkicu 3D na drewno");
        ensure(Arrays.equals(LocalBlender059.bytes(first),LocalBlender059.bytes(similar)),"same content");
        ensure(!LocalBlender059.revision(first).equals(LocalBlender059.revision(similar)),"different revision");
        step(h,previews,"undo","Cofnąłem");
        edit(h,previews,"Zmień kolor szkicu 3D na #333322");
        step(h,previews,"redo",SketchHistory059.NO_REDO);
        step(h,previews,"diff","obecny to #333322.");
        add(h,LocalBlender059.snapshot(original.getJSONObject("recipe")));
        step(h,previews,"undo",SketchHistory059.MISSING);
        step(h,previews,"redo",SketchHistory059.NO_REDO);
        ensure(Arrays.equals(source,LocalBlender059.bytes(original)),"unchanged source");
        JSONArray isolated=new JSONArray();
        isolated.put(new JSONObject().put("role","user").put("anchor",original));
        add(isolated,first);
        step(isolated,previews,"undo",SketchHistory059.MISSING);
        add(isolated,new JSONObject(first.toString()).put("previous_sketch",123));
        step(isolated,previews,"undo",SketchPreview059.INVALID);
        add(isolated,new JSONObject(first.toString()).put("next_sketch",new JSONArray()));
        step(isolated,previews,"redo",SketchPreview059.INVALID);
        isolated.put(new JSONObject().put("role","assistant").put("context_reset",true));
        step(isolated,previews,"undo",SketchPreview059.EMPTY);
        add(isolated,second);
        step(isolated,previews,"undo",SketchHistory059.MISSING);
    }

    public static void main(String[] args) throws Exception {
        commands();
        Path tmp=Paths.get("Dalvik".equals(System.getProperty("java.vm.name"))?
                "/data/local/tmp":System.getProperty("java.io.tmpdir"));
        File root=Files.createTempDirectory(tmp,"bob-sketch-history-").toFile();
        try{history(root);}finally{remove(root);}
        System.out.println("PASS: sketch edit history, 6 summaries, repeated undo/redo, branches, preview, export, reset");
    }
}
