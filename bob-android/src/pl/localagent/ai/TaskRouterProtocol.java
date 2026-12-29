package pl.localagent.ai;
import java.io.IOException;
import java.util.*;
import org.json.*;
final class TaskRouterProtocol{
    static final String[] ROUTES={"programming","model3d","material","image","analysis","unclear"};
    static JSONObject request(String task)throws Exception{
        if(task.length()<2||task.length()>1200)throw new IOException("Wpisz zadanie 2–1200 znaków.");
        JSONObject schema=CreativeProtocol.object(new JSONObject().put("tool",CreativeProtocol.type("string").put("enum",new JSONArray(Arrays.asList(ROUTES)))));
        String prompt="Klasyfikuj zadanie bez wykonywania. Zwróć dokładnie {tool}. programming=naprawa/tworzenie kodu, w tym kod dotyczący tekstur; model3d=stwórz fizyczny model, prosty rekwizyt; material=stwórz teksturę PBR/powtarzalną powierzchnię; image=wygeneruj obraz/zdjęcie/ilustrację; analysis=odczyt/analiza projektu bez zmiany; unclear=brak danych. Nie dopisuj żadnego tekstu.";
        return new JSONObject().put("model","local").put("messages",new JSONArray().put(new JSONObject().put("role","system").put("content",prompt)).put(new JSONObject().put("role","user").put("content",task))).put("temperature",0).put("max_tokens",40).put("response_format",new JSONObject().put("type","json_object").put("schema",schema));
    }
    static JSONObject parse(JSONObject result,String task)throws Exception{
        CreativeProtocol.keys(result,"tool");String tool=result.getString("tool");
        if(!Arrays.asList(ROUTES).contains(tool))throw new IOException("Nieprawidłowa klasyfikacja.");
        return result.put("prompt",task);
    }
}
