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
            JSONObject a=CreativeProtocol.validate(active.getJSONObject("recipe")),b=CreativeProtocol.validate(stored.getJSONObject("recipe"));
            JSONObject before=redo?a:b,after=redo?b:a;
            JSONArray bp=before.getJSONArray("parts"),ap=after.getJSONArray("parts");
            boolean append=before.getString("name").equals(after.getString("name"))&&SketchEdit059.same(before.get("materials"),after.get("materials"))&&ap.length()==bp.length()+1;
            if(append)for(int i=0;i<bp.length();i++)if(!SketchEdit059.same(bp.get(i),ap.get(i)))append=false;
            String change,summary;
            if(append){
                change="Dodano część: "+ap.getJSONObject(ap.length()-1).getString("name")+".";
                StringBuilder names=new StringBuilder();JSONArray parts=b.getJSONArray("parts");for(int i=0;i<parts.length();i++){if(i>0)names.append(", ");names.append(parts.getJSONObject(i).getString("name"));}summary="Części: "+names+".";
            }else if((change=SketchResize060.difference(before,after))!=null||(change=SketchSurface060.difference(before,after))!=null||(change=SketchMove061.difference(before,after))!=null||(change=SketchRemove061.difference(before,after))!=null||(change=SketchRotate061.difference(before,after))!=null||(change=SketchCorners061.difference(before,after))!=null||(change=SketchStackHeight066.difference(before,after))!=null){
                StringBuilder names=new StringBuilder();JSONArray parts=b.getJSONArray("parts");for(int i=0;i<parts.length();i++){if(i>0)names.append(", ");names.append(parts.getJSONObject(i).getString("name"));}summary="Części: "+names+".";
            }else{
                JSONObject draft=SketchEdit059.specification(a);
                JSONObject restored=SketchEdit059.specification(b);
                change=redo?SketchEdit059.difference(draft,restored):SketchEdit059.difference(restored,draft);
                summary=SketchEdit059.summary(restored);
            }
            if("diff".equals(operation))return message(change);

            String answer=(redo?"Ponowiłem":"Cofnąłem")+" zmianę szkicu 3D. "+summary;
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
