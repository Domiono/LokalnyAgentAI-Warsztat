package pl.localagent.ai;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.HashMap;
import org.json.JSONArray;
import org.json.JSONObject;

/** Opt-in: retained 40-row history, repeated edits, three undos, a new branch and process-like reloads. */
public final class SketchHistorySweep059 {
    private static final String[] ITEMS={"ławkę","stołek","stół","skrzynię","donicę","słupek","latarnię",
                                         "ogrodzenie","szafkę"};
    private static final String UNDO="Cofnij zmianę szkicu 3D",REDO="Ponów zmianę szkicu 3D";
    private static final String[] COMMANDS={
        "", "Zmień szerokość szkicu 3D na 137 cm", "Zmień materiał szkicu 3D na metal",
        "Zmień kolor szkicu 3D na #7E4B26", "Porównaj szkic 3D z poprzednią wersją",
        "Pokaż szkic 3D z tyłu", UNDO,UNDO,UNDO,REDO,REDO,REDO,UNDO,
        "Zmień wysokość szkicu 3D na 915 mm", REDO,UNDO,REDO,
        "Zmień wysokość szkicu 3D na 83 cm", UNDO,REDO,UNDO,UNDO,UNDO,UNDO,UNDO,
        REDO,REDO,REDO,REDO,REDO
    };
    // A: initial, B: wider, C: metal, D: recoloured, E: taller, F: back to C via a different parent.
    private static final String EXPECTED="ABCDDDCBABCDCEECEFEFECBAABCEFF";
    private static void ensure(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    private static void remove(File file)throws Exception {
        File[] children=file.listFiles();
        if(children!=null)for(File next:children)remove(next);
        Files.delete(file.toPath());
    }

    private static SketchPreview059.Result perform(String text,JSONArray history,File previews)throws Exception {
        if(text.startsWith("Wymodeluj")) {
            JSONObject recipe=TemplatePreset.parse(text);
            return new SketchPreview059.Result("Recepta",null,LocalBlender059.snapshot(recipe));
        }
        String op=SketchHistory059.request(text);
        if(op!=null)return SketchHistory059.handle(history,previews,op);
        String[] edit=SketchEdit059.request(text);
        if(edit!=null)return SketchEdit059.edit(history,null,previews,edit);
        int view=SketchPreview059.request(text);
        if(view<0)throw new AssertionError(text);
        return SketchPreview059.preview(history,previews,view);
    }

    private static void series(Path root,int count)throws Exception {
        JSONArray history=new JSONArray();
        File previews=root.resolve("previews").toFile();
        Path snapshot=root.resolve("chat.json");
        Runtime rt=Runtime.getRuntime();
        int images=0,reloads=0,messages=0,maxSize=0;
        for(int item=0;item<count;item++) {
            HashMap<Character,String> revisions=new HashMap<>(),imagesByState=new HashMap<>();
            String original="Wymodeluj lokalnie "+ITEMS[item]+" z drewna 130x55x83 cm";
            for(int step=0;step<COMMANDS.length;step++) {
                String text=step==0?original:COMMANDS[step];
                long start=System.nanoTime();
                history=ChatProtocol.append(history,"user",text);
                SketchPreview059.Result result=perform(text,history,previews);
                history=ChatProtocol.append(history,"assistant",result.answer);
                JSONObject row=ChatMedia.attach(history.getJSONObject(history.length()-1),result.image,null);
                if(result.anchor!=null)row.put("anchor",result.anchor);
                byte[] json=history.toString().getBytes(StandardCharsets.UTF_8);
                if(step%5==4) {
                    Files.write(snapshot,json);
                    json=Files.readAllBytes(snapshot);
                    reloads++;
                }
                history=new JSONArray(new String(json,StandardCharsets.UTF_8));
                long micros=(System.nanoTime()-start)/1000;
                long bytes=rt.totalMemory()-rt.freeMemory();
                maxSize=Math.max(maxSize,json.length);
                messages+=2;
                ensure(history.length()==Math.min(messages,40),"retained history");
                String prefix=item+" "+step+" ";
                JSONObject anchor=SketchPreview059.latest(history);
                ensure(anchor!=null,prefix+result.answer);
                String revision=LocalBlender059.revision(anchor);
                char expected=EXPECTED.charAt(step);
                if(!revisions.containsKey(expected)) {
                    ensure(!revisions.containsValue(revision),prefix+"new revision");
                    revisions.put(expected,revision);
                }
                ensure(revision.equals(revisions.get(expected)),prefix+expected+" "+result.answer);
                JSONObject spec=SketchEdit059.specification(anchor.getJSONObject("recipe"));
                String summary=SketchEdit059.summary(spec);
                int width=(int)Math.round(spec.getDouble("width")*1000),height=(int)Math.round(spec.getDouble("height")*1000);
                ensure(width==(expected=='A'?1300:1370)&&height==(expected=='E'?915:830),prefix+summary);
                ensure(spec.getString("surface").equals(expected=='A'||expected=='B'?"wood":"metal"),prefix+summary);
                ensure(summary.contains("#7E4B26")== (expected=='D'),prefix+summary);
                if(step==4)ensure(result.answer.contains("obecny to #7E4B26"),prefix+result.answer);
                if(step==14||step==29)ensure(result.answer.equals(SketchHistory059.NO_REDO),prefix+result.answer);
                if(step==24)ensure(result.answer.equals(SketchHistory059.MISSING),prefix+result.answer);
                boolean image=step!=0&&step!=4&&step!=14&&step!=24&&step!=29;
                ensure((result.image!=null)==image,prefix+result.answer);
                String rgb="-";
                if(image) {
                    byte[] png=Files.readAllBytes(new File(previews,result.image).toPath());
                    PngAlpha056.Decoded pic=PngAlpha056.decode(png);
                    ensure(pic.w==320&&pic.h==320&&pic.ch==3,prefix+"PNG");
                    rgb=ArtifactPhoto.sha(pic.pixels);
                    char key=step==5?'R':expected=='F'?'C':expected;
                    if(!imagesByState.containsKey(key))imagesByState.put(key,rgb);
                    ensure(imagesByState.get(key).equals(rgb),prefix+"repeated RGB");
                    images++;
                }
                System.out.println("HISTORY059 "+item+" "+step+" "+expected+" "+rgb+" "
                        +ArtifactPhoto.sha(summary.getBytes(StandardCharsets.UTF_8))+" "+micros+" "+bytes);
            }
            ensure(revisions.size()==6&&new java.util.HashSet<>(imagesByState.values()).size()==6,
                   "six states "+item);
        }
        System.out.println("PASS history: "+count+" templates, "+messages+" messages, "+images+" images, "
                +reloads+" file reloads, "+maxSize+" max JSON bytes, "+rt.maxMemory()+" heap limit");
    }

    public static void main(String[] args)throws Exception {
        int count=args.length==0?1:Integer.parseInt(args[0]);
        if(count<1||count>ITEMS.length||EXPECTED.length()!=COMMANDS.length)throw new IllegalArgumentException();
        Path tmp=Paths.get("Dalvik".equals(System.getProperty("java.vm.name"))?
                "/data/local/tmp":System.getProperty("java.io.tmpdir"));
        Path root=Files.createTempDirectory(tmp,"bob-history-sweep-");
        try{series(root,count);}finally{remove(root.toFile());}
    }
}
