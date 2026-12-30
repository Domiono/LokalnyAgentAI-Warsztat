package pl.localagent.ai;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONObject;

public final class TestFormatSupport059 {
    static final String BLENDER = "https://docs.blender.org/manual/en/latest/formats.html";
    static final String GODOT = "https://docs.godotengine.org/en/stable/formats.html";
    static final String PACKED = "A single .glb file contains mesh data and textures.";
    static final String EXTERNAL = "Separate .gltf and .bin files refer to external textures.";
    static final String SUPPORTED = "A model in glTF can export its textures separately.";
    static final String QUESTION = "Blender Godot GLB glTF texture";

    static void ensure(boolean ok, String context) {
        if (!ok) throw new AssertionError(context);
    }

    static PublicResearch.Result run(String godot, boolean official) throws Exception {
        JSONArray links = new JSONArray();
        for (String url : Arrays.asList(BLENDER,GODOT)) links.put(new JSONObject().put("url",url));
        JSONObject found = new JSONObject().put("links",links).put("scope",official?"official_docs":"web");
        List<String> visited = new ArrayList<>(), previews = new ArrayList<>();
        PublicResearch.Result result = PublicResearch.readResults(QUESTION,QUESTION,found,m->{},
            (u,t,b)->previews.add(b), Collections.emptySet(),url->{
                visited.add(url);
                StringBuilder html=new StringBuilder("<title>Formats</title>");
                for(int i=0;i<40;i++)html.append("<p>Background topic number ").append(i)
                    .append(" gives some unrelated context.</p>");
                for(String row : url.equals(BLENDER)?Arrays.asList(PACKED,EXTERNAL):Arrays.asList(godot))
                    html.append("<p>").append(row).append("</p>");
                return PublicWeb.extractPage(url,html.toString());
            });
        ensure(visited.equals(Arrays.asList(BLENDER,GODOT)),"read count");
        if (official && godot.equals(SUPPORTED)) {
            ensure(previews.get(0).contains(PACKED) && previews.get(1).contains(SUPPORTED),"preview");
            JSONArray first=result.readSources.getJSONObject(0).getJSONArray("excerpts");
            JSONArray second=result.readSources.getJSONObject(1).getJSONArray("excerpts");
            ensure(first.length()<=32 && first.getString(0).equals(PACKED)
                    && first.getString(1).equals(EXTERNAL) && second.getString(0).equals(SUPPORTED),"evidence lost");
        }
        return result;
    }

    public static void main(String[] args) throws Exception {
        ensure(run(SUPPORTED,true).text.contains("wybrałbym GLB"),"verified comparison");
        ensure(!run(SUPPORTED,false).text.contains("wybrałbym GLB"),"missing official source");
        for (String s : Arrays.asList(
            "Older releases do not export textures with glTF and require loading them separately.",
            "A glTF model cannot export its textures separately.",
            "A glTF model can never export textures separately.",
            "Tools may claim they export glTF textures separately, but they don't.",
            "Tools can export glTF textures separatelyTest.",
            "Can I export glTF textures separately?",
            "Textures in glTF can be viewed separately.",
            "Textures can be exported today. Another glTF model was supplied separately.",
            SUPPORTED.substring(0,SUPPORTED.length()-1))) {
            ensure(!run(s,true).text.contains("wybrałbym GLB"),s);
        }
        String negated="A single .glb file does not contain model textures.";
        ensure(FormatSupport059.proof(BLENDER,Arrays.asList(PACKED,EXTERNAL,negated)).isEmpty(),"conflict");
        ensure(FormatSupport059.proof(BLENDER,Arrays.asList(PACKED,
            EXTERNAL.replace("Separate","No separate"))).isEmpty(),"negative");
        ensure(FormatSupport059.proof("https://docs.blender.org.example.org/",
            Arrays.asList(PACKED,EXTERNAL)).isEmpty(),"lookalike");
        ensure(FormatSupport059.proof(GODOT,Arrays.asList(PACKED,EXTERNAL)).isEmpty(),"wrong authority");
        ensure(FormatSupport059.proof(BLENDER,Arrays.asList(SUPPORTED)).isEmpty(),"wrong author");
        ensure(FormatSupport059.proof(GODOT,Arrays.asList(SUPPORTED+" Other unrelated sentence."))
            .equals(Arrays.asList(SUPPORTED)),"one complete sentence");
        ensure(FormatSupport059.proof(BLENDER,Arrays.asList(PACKED,
            EXTERNAL.replace(".bin",".bind"))).isEmpty(),"extension");
        ensure(FormatSupport059.proof(BLENDER,Arrays.asList(PACKED)).isEmpty(),"missing external");
        ensure(FormatSupport059.proof(BLENDER,Arrays.asList(EXTERNAL)).isEmpty(),"missing packed");
        ensure(FormatSupport059.proof(GODOT,Arrays.asList(
            String.join("",Collections.nCopies(1001,"x"))+SUPPORTED)).isEmpty(),"row cap");
        System.out.println("PASS: GLB support sentences retained, negative, conflicting and unrelated claims rejected");
    }
}
