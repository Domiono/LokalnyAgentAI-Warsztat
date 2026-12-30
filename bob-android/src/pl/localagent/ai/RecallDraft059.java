package pl.localagent.ai;

import org.json.JSONArray;
import org.json.JSONObject;

/** Retrieve only the user's most recent completed turn, never send or run it. */
final class RecallDraft059 {
    static final String LABEL="Edytuj kopię ostatniej wiadomości";
    static final String READY="Wstawiłem kopię. Możesz ją zmienić i wysłać jako nową wiadomość.";
    static String last(JSONArray history) {
        if(history==null||history.length()<2)return null;
        final JSONObject request=history.optJSONObject(history.length()-2);
        final JSONObject reply=history.optJSONObject(history.length()-1);
        if(request==null||reply==null||!"user".equals(request.optString("role"))||
                !"assistant".equals(reply.optString("role"))||
                request.optBoolean("context_reset",false)||reply.optBoolean("context_reset",false)||
                !(request.opt("content") instanceof String)||!(reply.opt("content") instanceof String)||
                reply.optString("content").trim().isEmpty())return null;
        String raw=request.optString("content");
        if(raw.trim().isEmpty()||raw.codePointCount(0,raw.length())>8000||
                raw.indexOf('\0')>=0||PersonalMemory.sensitive(raw))return null;
        return raw;
    }
}
