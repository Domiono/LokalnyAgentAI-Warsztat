package pl.localagent.ai;
import org.json.*;
import java.io.IOException;
final class PhotoProtocol {
    static JSONObject create(String prompt,int steps,int seed)throws Exception{
        if(prompt==null||prompt.length()<3||prompt.length()>1000||prompt.startsWith("-")||prompt.matches("(?s).*\\p{Cntrl}.*"))throw new IOException("Wpisz opis obrazu (3–1000 znaków).");
        if(steps!=4)throw new IOException("Zweryfikowany profil używa 4 kroków.");
        if(seed<0)throw new IOException("Nieprawidłowe ziarno.");
        return new JSONObject().put("prompt",prompt).put("steps",steps).put("seed",seed).put("width",512).put("height",512);
    }
}
