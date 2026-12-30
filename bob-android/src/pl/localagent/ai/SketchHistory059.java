package pl.localagent.ai;

import java.io.File;
import org.json.JSONArray;
import org.json.JSONObject;

/** Only traverse edits linked to the active recipe and retained in this conversation. */
final class SketchHistory059 {
    static final String MISSING="Nie widzę wcześniejszej wersji tego szkicu 3D w bieżącej rozmowie.";
    static final String NO_REDO="Nie ma cofniętej zmiany do ponowienia.";

    static String request(String text) {
        switch(NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("(?<![ .!?])[ .!?]+$","")) {
            case "cofnij ostatnia zmiane szkicu 3d":
            case "cofnij zmiane szkicu 3d":
            case "przywroc poprzednia wersje szkicu 3d":return "undo";
            case "ponow zmiane szkicu 3d":
            case "przywroc cofnieta zmiane szkicu 3d":return "redo";
            case "porownaj szkic 3d z poprzednia wersja":
            case "co sie zmienilo w szkicu 3d":return "diff";
            default:return null;
        }
    }

    private static JSONObject find(JSONArray history,JSONObject active,String key) {
        for(int i=history.length()-1;i>=0;i--) {
            JSONObject row=history.optJSONObject(i);
            if(row==null)continue;
            if(row.optBoolean("context_reset",false))break;
            if(!"assistant".equals(row.optString("role")))continue;
            JSONObject anchor=row.optJSONObject("anchor");
            if(anchor==null||anchor==active||!"local_blender".equals(anchor.optString("kind")))continue;
            try {
                if(key.equals(LocalBlender059.revision(anchor)))return anchor;
            }catch(Exception invalid) {
                // Older, unreadable drafts cannot be an authenticated match.
            }
        }
        return null;
    }

    private static SketchPreview059.Result message(String answer) {
        return new SketchPreview059.Result(answer,null,null);
    }

    static SketchPreview059.Result handle(JSONArray history,File previews,String operation) {
        JSONObject active=SketchPreview059.latest(history);
        if(active==null)return message(SketchPreview059.EMPTY);
        try {
            String key=LocalBlender059.revision(active);
            boolean redo="redo".equals(operation);
            if(!redo&&!"undo".equals(operation)&&!"diff".equals(operation))return message(SketchPreview059.INVALID);
            String field=redo?"next_sketch":"previous_sketch";
            if(!active.has(field))return message(redo?NO_REDO:MISSING);
            Object link=active.opt(field);
            if(!(link instanceof String)||!((String)link).matches("[0-9a-f]{64}"))
                return message(SketchPreview059.INVALID);
            JSONObject stored=find(history,active,(String)link);
            if(stored==null)return message(redo?NO_REDO:MISSING);
            if(redo&&!key.equals(stored.opt("previous_sketch")))return message(SketchPreview059.INVALID);
            JSONObject draft=SketchEdit059.specification(active.getJSONObject("recipe"));
            JSONObject restored=SketchEdit059.specification(stored.getJSONObject("recipe"));
            String change=redo?SketchEdit059.difference(draft,restored):SketchEdit059.difference(restored,draft);
            if("diff".equals(operation))return message(change);

            String answer=(redo?"Ponowiłem":"Cofnąłem")+" zmianę szkicu 3D. "+SketchEdit059.summary(restored);
            SketchPreview059.Result result=SketchPreview059.present(previews,stored.getJSONObject("recipe"),
                    "studio",answer);
            if(result.anchor!=null) {
                LocalBlender059.copyLinks(stored,result.anchor);
                if(!redo)result.anchor.put("next_sketch",key);
            }
            return result;
        }catch(MaterialChat059.Invalid invalid) {
            return message(invalid.getMessage());
        }catch(Exception invalid) {
            return message(SketchPreview059.INVALID);
        }
    }
}
