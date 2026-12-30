package pl.localagent.ai;

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Opt-in emulator/JVM test. Copy only into the disposable QA compilation tree.
 * No activities, network, model or persistent project data required.
 */
public final class GraphicsStress059 {
    private static final String[] OBJECTS = {"ławkę", "szafkę", "donicę", "latarnię",
            "stołek", "stół", "skrzynię", "słupek", "ogrodzenie"};
    private final Map<String,List<Long>> times = new LinkedHashMap<>();
    private final File root;
    private final JSONObject report = new JSONObject();
    private long heapSample;

    private GraphicsStress059(File root) { this.root = root; }

    private static void ensure(boolean ok, String label) {
        if (!ok) throw new AssertionError(label);
    }

    private void measure(String name, long start) {
        long elapsed = (System.nanoTime()-start)/1000;
        List<Long> samples = times.get(name);
        if (samples==null) {
            samples = new ArrayList<>();
            times.put(name, samples);
        }
        samples.add(elapsed);
        Runtime runtime = Runtime.getRuntime();
        heapSample = Math.max(heapSample, runtime.totalMemory()-runtime.freeMemory());
    }

    private JSONArray persist(JSONArray history) throws Exception {
        Path file = new File(root,"history.json").toPath();
        byte[] raw = history.toString().getBytes(StandardCharsets.UTF_8);
        ensure(VerifiedSave049.writeVerified(raw, ()->Files.newOutputStream(file),
                ()->Files.readAllBytes(file)), "history readback");
        return new JSONArray(new String(Files.readAllBytes(file),StandardCharsets.UTF_8));
    }

    private void drafts(int count) throws Exception {
        JSONArray history = new JSONArray();
        for (int i=0; i<count; i++) {
            long start = System.nanoTime();
            int w=50+i, d=32+(i*17)%65, h=50+(i*23)%135;
            String text = "Wymodeluj lokalnie "+OBJECTS[i%OBJECTS.length]+" "+w+"x"+d+"x"+h+" cm";
            JSONObject original = TemplatePreset.parse(text);
            ensure(original!=null && CreativeIntent.localOnly(text), "draft request");
            JSONObject anchor = LocalBlender059.snapshot(original);
            history = ChatProtocol.append(history,"user",text);
            history = ChatProtocol.append(history,"assistant","Zapisz receptę 3D.");
            history.getJSONObject(history.length()-1).put("anchor",anchor);
            ensure(history.length()==Math.min((i+1)*2,40), "bounded history");
            measure("draft", start);
            if ((i+1)%7==0 || i==count-1) {
                start = System.nanoTime();
                history = persist(history);
                byte[] data = LocalBlender059.bytes(history.getJSONObject(history.length()-1).getJSONObject("anchor"));
                ensure(Arrays.equals(data, LocalBlender059.bytes(anchor)), "restored JSON");
                ensure(!ChatProtocol.conversation(history).toString().contains("recipe"), "private recipe data in prompt");
                measure("save_reload", start);
            }
        }
        report.put("drafts",count).put("draft_history_rows",history.length())
                .put("history_bytes",new File(root,"history.json").length());
    }

    private static boolean staged(File dir, String milestone) {
        File[] paths = dir.listFiles();
        if (paths!=null) for (File path : paths) {
            if (path.getName().startsWith(".pbr-")
                    && (milestone==null || new File(path,milestone).isFile())) return true;
        }
        return false;
    }

    private void interruptions(File jobs) throws Exception {
        final File target = new File(jobs,"interrupted");
        final JSONObject recipe = MaterialProtocol.preset("wood",512,42);
        for (String milestone : new String[]{null, "basecolor.png", "normal.png"}) {
            long start = System.nanoTime();
            AtomicReference<Throwable> error = new AtomicReference<>();
            Thread writer = new Thread(()->{
                try { MaterialEngine.write(target,recipe); }
                catch (Throwable failure) { error.set(failure); }
            }, "PBR test writer");
            writer.start();
            boolean seen = false;
            while (writer.isAlive() && System.nanoTime()-start<60000000000L) {
                if (staged(jobs, milestone)) {
                    seen = true;
                    break;
                }
                Thread.sleep(2);
            }
            writer.interrupt();
            writer.join(30000);
            ensure(seen && !writer.isAlive(), "writer did not reach interruptible phase");
            ensure(error.get() instanceof IOException, "cancelled writer did not report interruption");
            ensure(!target.exists() && !staged(jobs,null), "partial output left after cancellation");
            measure("cancelled_write",start);
        }
        MaterialEngine.write(target,recipe);
        ensure(target.isDirectory() && target.list().length==5, "retry after interruption");
        report.put("cancelled",3).put("retry",true);
    }

    private void materials(int maxSize,boolean mapped) throws Exception {
        JSONObject digests=new JSONObject();
        File jobs = new File(root,"materials"), previews = new File(root,"previews");
        ensure(jobs.mkdir(), "job directory");
        interruptions(jobs);
        JSONArray history = new JSONArray();
        for (int i=0; i<MaterialProtocol.KINDS.length; i++) {
            String kind = MaterialProtocol.KINDS[i];
            byte[] original=null;
            if(mapped) {
                JSONObject draft=LocalBlender059.snapshot(TemplatePreset.parse("Wymodeluj lokalnie "+OBJECTS[i]));
                original=LocalBlender059.bytes(draft);
                history=ChatProtocol.append(history,"assistant","Szkic 3D");
                history.getJSONObject(history.length()-1).put("anchor",draft);
            }
            int n = i==0 ? maxSize : i==1 ? Math.min(512,maxSize) : 256;
            String id = UUID.randomUUID().toString();
            File target = new File(jobs,id);
            JSONObject recipe = MaterialProtocol.preset(kind,n,42);
            long start = System.nanoTime();
            MaterialEngine.write(target, recipe);
            measure("material_"+n,start);
            byte[] color = Files.readAllBytes(new File(target,"basecolor.png").toPath());
            String image = ChatMedia.save(previews,color);
            history = ChatProtocol.append(history,"assistant","Materiał PBR "+kind);
            history.getJSONObject(history.length()-1).put("image",image).put("material_id",id)
                    .put("anchor",new JSONObject().put("kind","material").put("job",id));
            history = persist(history);
            ensure(PbrVerify054.latest(history,jobs,previews).contains("4/4 z identycznymi"),"verified archive");
            if(mapped) {
                start=System.nanoTime();
                SketchPreview059.Result result=SketchMap059.preview(history,jobs,previews,0);
                measure("mapped_sketch",start);
                ensure(result.image!=null&&result.answer.contains("(4 mapy "+n+" × "+n+")"),"PBR sketch");
                history=ChatProtocol.append(history,"assistant",result.answer);
                history.getJSONObject(history.length()-1).put("image",result.image).put("anchor",result.anchor);
                ensure(Arrays.equals(original,LocalBlender059.bytes(SketchPreview059.latest(history))),"source");
                byte[] png=Files.readAllBytes(new File(previews,result.image).toPath());
                PngAlpha056.Decoded pic=PngAlpha056.decode(png);
                ensure(pic.w==320&&pic.h==320&&pic.ch==3,"PBR size");
                digests.put(kind,ArtifactPhoto.sha(pic.pixels));
            }
            for (String side : new String[]{"lewej","prawej"}) {
                start = System.nanoTime();
                PbrSphere059.Preview result = PbrSphere059.preview(history,jobs,previews,side);
                ensure(result.image!=null && result.answer.contains("Światło z "+side),"sphere preview");
                history = ChatProtocol.append(history,"assistant",result.answer);
                history.getJSONObject(history.length()-1).put("image",result.image);
                measure("sphere",start);
            }
        }
        ensure(jobs.list().length==MaterialProtocol.KINDS.length+1, "unexpected regenerated maps");
        history = persist(history);
        ensure(PbrVerify054.latest(history,jobs,previews).contains("4/4"), "restored material");
        report.put("materials",MaterialProtocol.KINDS.length);
        if(mapped)report.put("mapped_sketch_rgb",digests);
    }

    private void print() throws Exception {
        JSONObject metrics = new JSONObject();
        for (Map.Entry<String,List<Long>> entry : times.entrySet()) {
            List<Long> v = entry.getValue();
            Collections.sort(v);
            int n = v.size();
            metrics.put(entry.getKey(), new JSONObject().put("count",n)
                    .put("median_ms",(v.get((n-1)/2)+v.get(n/2))/2000.0)
                    .put("p95_ms",v.get((int)Math.ceil(.95*n)-1)/1000.0)
                    .put("max_ms",v.get(n-1)/1000.0));
        }
        report.put("timings",metrics).put("max_sampled_heap_bytes",heapSample)
                .put("heap_limit_bytes",Runtime.getRuntime().maxMemory());
        System.out.println(report.toString());
    }

    private static void remove(File node) throws IOException {
        File[] children = node.listFiles();
        if (children!=null) for (File child : children) remove(child);
        Files.delete(node.toPath());
    }

    public static void main(String[] args) throws Exception {
        int drafts = args.length>0 ? Integer.parseInt(args[0]) : 96;
        int maxSize = args.length>1 ? Integer.parseInt(args[1]) : 512;
        ensure(drafts>=20 && drafts<=500 && (maxSize==256 || maxSize==512 || maxSize==1024),"args");
        Path tmp = Paths.get("Dalvik".equals(System.getProperty("java.vm.name")) ?
                "/data/local/tmp" : System.getProperty("java.io.tmpdir"));
        File root = Files.createTempDirectory(tmp,"bob-graphics-stress-").toFile();
        try {
            GraphicsStress059 probe = new GraphicsStress059(root);
            probe.drafts(drafts);
            probe.materials(maxSize,args.length>2&&"mapped".equals(args[2]));
            probe.print();
        } finally {
            remove(root);
        }
    }
}
