package pl.localagent.ai;

import java.io.File;
import java.io.InterruptedIOException;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONObject;

/** Find only the latest local draft created since the last conversation reset. */
final class SketchPreview059 {
    static final String EMPTY="Nie ma lokalnego szkicu 3D. Napisz np. „Wymodeluj lokalnie drewnianą ławkę”.";
    static final String INVALID="Nie potwierdziłem danych ostatniego szkicu 3D. Wczytaj ponownie sprawdzoną receptę.";
    static final String[] DIRECTIONS={"z ukosa","z przodu","z tyłu","z lewej","z prawej","z góry"};
    static final String[] VIEWS={"studio","front","back","left","right","top"};
    private static final Pattern COMMAND=Pattern.compile(
            "(?:pokaz|wyswietl|podejrzyj|zwizualizuj) (?:mi )?(?:ostatni )?szkic 3d"
            +"(?: z (ukosa|przodu|tylu|lewej|prawej|gory)(?: strony)?)?[.!?]*");

    static final class Result {
        final String answer,image;
        final JSONObject anchor;
        Result(String answer,String image,JSONObject anchor){
            this.answer=answer;this.image=image;this.anchor=anchor;
        }
    }

    static int request(String text) {
        Matcher match=COMMAND.matcher(ChatProtocol.folded(text.trim()).replaceAll("\\s+"," "));
        if(!match.matches())return -1;
        if(match.group(1)==null)return 0;
        for(int i=0;i<DIRECTIONS.length;i++)
            if(ChatProtocol.folded(DIRECTIONS[i].substring(2)).equals(match.group(1)))return i;
        return -1;
    }

    static JSONObject latest(JSONArray history) {
        for(int i=history.length()-1;i>=0;i--) {
            JSONObject row=history.optJSONObject(i);
            if(row==null)continue;
            if(row.optBoolean("context_reset",false))break;
            if(!"assistant".equals(row.optString("role")))continue;
            JSONObject anchor=row.optJSONObject("anchor");
            if(anchor!=null&&"local_blender".equals(anchor.optString("kind")))return anchor;
        }
        return null;
    }

    static Result preview(JSONArray history,File previews,int view) {
        JSONObject anchor=latest(history);
        if(anchor==null)return new Result(EMPTY,null,null);
        String answer="Szkic 3D "+DIRECTIONS[view]+". To przybliżony podgląd kształtu i materiałów bez uruchamiania Blendera.";
        Result result=present(previews,anchor.optJSONObject("recipe"),VIEWS[view],answer);
        try {
            LocalBlender059.copyLinks(anchor,result.anchor);
            return result;
        }catch(Exception invalid) {
            return new Result(INVALID,null,null);
        }
    }

    static Result present(File previews,JSONObject recipe,String view,String answer) {
        try {
            JSONObject copy=LocalBlender059.snapshot(recipe);
            byte[] png=SketchRenderer059.render(copy.getJSONObject("recipe"),view);
            String file=ChatMedia.save(previews,png);
            return new Result(answer,file,copy);
        }catch(InterruptedIOException stopped) {
            return new Result("Anulowano szkic.",null,null);
        }catch(Exception invalid) {
            return new Result(INVALID,null,null);
        }
    }
}
