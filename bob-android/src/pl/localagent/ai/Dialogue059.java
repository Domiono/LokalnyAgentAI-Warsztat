package pl.localagent.ai;

import org.json.JSONException;
import org.json.JSONObject;

/** Context comes from the immediately preceding local tool result only. */
final class Dialogue059 {
    static final class Result {
        final String answer;
        final JSONObject anchor;
        Result(String answer, JSONObject anchor) {
            this.answer = answer;
            this.anchor = anchor;
        }
    }

    static Result reply(String text, JSONObject anchor) throws JSONException {
        String previous = null;
        if (anchor != null && "everyday059".equals(anchor.optString("kind"))
                && anchor.opt("context") instanceof String) previous = anchor.getString("context");
        Everyday059.Result result = Everyday059.run(text, previous);
        if (result == null) return null;
        JSONObject evidence = result.context == null ? null
                : new JSONObject().put("kind", "everyday059").put("context", result.context);
        return new Result(result.answer, evidence);
    }
}
