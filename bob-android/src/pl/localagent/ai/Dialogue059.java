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
    static boolean clarification(String text,String previous){
        if(previous==null||previous.isEmpty())return false;
        String t=ChatProtocol.folded(text.trim()).replaceFirst("[ .!?]+$","");
        java.util.regex.Matcher m=java.util.regex.Pattern.compile("(?:co to znaczy|co masz na mysli|co to oznacza|wyjasnij)(?:\\s+[\"„“]([^\"”]+)[\"”])?").matcher(t);
        return m.matches()&&(m.group(1)==null||ChatProtocol.folded(previous).contains(m.group(1).trim()));
    }
    static String clarifyTemplate(String text,String previous){
        String p=previous==null?"":ChatProtocol.folded(previous);
        if(clarification(text,previous)&&p.contains("model")&&p.contains("szablon")&&p.contains("dalszego dopracowania"))
            return "Chodzi o to, że gotowe szablony tworzą prostą siatkę 3D z wymiarami i materiałami. Model o nietypowym kształcie wymaga dodatkowego modelowania, dopasowania geometrii i tekstur w Blenderze. Mogę przygotować szkic i receptę; nie gwarantuję gotowego realistycznego modelu.";
        return null;
    }
}
