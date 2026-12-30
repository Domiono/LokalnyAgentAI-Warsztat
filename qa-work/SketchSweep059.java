package pl.localagent.ai;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Opt-in companion to graphics_sketch059.py. Emits RGB digests and timings only.
 * With "stress", add a dense 40-part draft to exercise reduced supersampling.
 */
public final class SketchSweep059 {
    private static final String[] PHRASES={
        "ławki 280x40x88 cm","metalowego słupka 18x18x90 cm","szafki 80x40x85 cm",
        "czarnej drewnianej skrzyni 90x70x65 cm","ogrodzenia 12x0,14x1 m",
        "kamiennej donicy 65x45x50 cm","zielonego stołka z tkaniny 42x39x47 cm",
        "czarnej metalowej latarni 1,2x0,4x3,8 m","stołu 12x12x15 cm"
    };

    private static JSONObject primitives(String shape,int count) throws Exception {
        JSONObject base=TemplatePreset.parse("Wymodeluj szafkę");
        JSONArray mats=new JSONArray().put(base.getJSONArray("materials").getJSONObject(0));
        JSONArray parts=new JSONArray();
        for(int i=0;i<count;i++) {
            parts.put(new JSONObject().put("name","element"+i).put("shape",shape)
                    .put("material","primary").put("bevel",.014)
                    .put("size",CreativeTemplates.vec(.5,.4,shape.equals("torus")?.21:.65))
                    .put("position",CreativeTemplates.vec(.006*i,.009*(i%3),.004*i))
                    .put("rotation",CreativeTemplates.vec(5,20,10+3*i)));
        }
        return base.put("parts",parts).put("materials",mats);
    }

    private static void sweep(String name,JSONObject recipe) throws Exception {
        Runtime rt=Runtime.getRuntime();
        for(String view:SketchPreview059.VIEWS) {
            long start=System.nanoTime();
            byte[] png=SketchRenderer059.render(recipe,view);
            long micros=(System.nanoTime()-start)/1000;
            PngAlpha056.Decoded pic=PngAlpha056.decode(png);
            if(pic.w!=320||pic.h!=320||pic.ch!=3)throw new AssertionError(name);
            System.out.println("SKETCH059 "+name+" "+view+" "+ArtifactPhoto.sha(pic.pixels)
                    +" "+micros+" "+(rt.totalMemory()-rt.freeMemory()));
        }
    }

    public static void main(String[] args) throws Exception {
        for(String phrase:PHRASES) {
            JSONObject recipe=TemplatePreset.parse("Zrób model 3D "+phrase);
            sweep(recipe.getString("name"),recipe);
        }
        for(String shape:CreativeProtocol.SHAPES)sweep(shape,primitives(shape,1));
        if(args.length>0&&args[0].equals("stress"))sweep("dense",primitives("torus",40));
    }
}
