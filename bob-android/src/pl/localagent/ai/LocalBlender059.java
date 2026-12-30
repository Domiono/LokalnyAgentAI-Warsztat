package pl.localagent.ai;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

/** A recipe is local JSON data. Revalidate it when exporting a prior chat message. */
final class LocalBlender059 {
    static final int EXPORT=315;
    static final int CAP=65536;

    static JSONObject snapshot(JSONObject recipe) throws Exception {
        JSONObject copy=new JSONObject(CreativeProtocol.validate(recipe).toString());
        JSONObject anchor=new JSONObject().put("kind","local_blender").put("recipe",copy);
        bytes(anchor);
        return anchor;
    }

    static byte[] bytes(JSONObject anchor) throws Exception {
        if(anchor==null||!"local_blender".equals(anchor.optString("kind")))
            throw new IOException("Brak lokalnej recepty.");
        JSONObject recipe=CreativeProtocol.validate(anchor.getJSONObject("recipe"));
        byte[] raw=recipe.toString(2).getBytes(StandardCharsets.UTF_8);
        if(raw.length==0||raw.length>CAP)throw new IOException("Zbyt długa recepta.");
        return raw;
    }
}
