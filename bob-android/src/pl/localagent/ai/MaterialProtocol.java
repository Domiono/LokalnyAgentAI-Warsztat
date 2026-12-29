package pl.localagent.ai;
import org.json.*;
import java.util.*;
import java.io.IOException;

final class MaterialProtocol {
    static final String[] KINDS={"asphalt","brick","concrete","wood","stone","metal","fabric","sand"};
    static final double[][] COLORS={{.19,.20,.21},{.57,.23,.13},{.48,.46,.43},{.49,.27,.12},{.39,.42,.42},{.32,.34,.36},{.21,.32,.40},{.72,.60,.38}};
    static final double[] ROUGH={.9,.85,.82,.72,.87,.45,.9,.95};
    static JSONObject preset(String kind,int n,int seed)throws Exception{
        int i=Arrays.asList(KINDS).indexOf(kind);if(i<0)throw new IOException("Nieznany materiał.");
        return validate(new JSONObject().put("kind",kind).put("color",CreativeTemplates.vec(COLORS[i])).put("roughness",ROUGH[i]).put("scale",3).put("seed",seed).put("resolution",n));
    }
    static JSONObject validate(JSONObject v)throws Exception{
        CreativeProtocol.keys(v,"kind","color","roughness","scale","seed","resolution");
        if(!Arrays.asList(KINDS).contains(v.getString("kind")))throw new IOException("Nieznany typ materiału.");
        CreativeProtocol.vector(v.getJSONArray("color"),0,1);CreativeProtocol.number(v.get("roughness"),.1,1);CreativeProtocol.number(v.get("scale"),1,8);
        Object n=v.get("resolution"),seed=v.get("seed");
        if(!(n instanceof Number)||!(seed instanceof Number))throw new IOException("Rozdzielczość/ziarno muszą być liczbami.");
        int a=((Number)n).intValue(),b=((Number)seed).intValue();
        if(((Number)n).doubleValue()!=a||((Number)seed).doubleValue()!=b||!Arrays.asList(256,512,1024).contains(a)||b<0)throw new IOException("Nieprawidłowa rozdzielczość lub ziarno.");
        return v;
    }
    static JSONObject request(String task)throws Exception{
        if(task.length()<3||task.length()>1200)throw new IOException("Opisz materiał.");
        JSONObject schema=CreativeProtocol.object(new JSONObject().put("kind",CreativeProtocol.type("string").put("enum",new JSONArray(Arrays.asList(KINDS)))).put("color",CreativeProtocol.vec(0,1)).put("roughness",CreativeProtocol.num(.1,1)).put("scale",CreativeProtocol.num(1,8)));
        String prompt="Dobierz parametry tekstury do gry. Typ asphalt/asfalt, brick/cegła, concrete/beton, wood/drewno, stone/kamień, metal, fabric/tkanina, sand/piasek. Kolor sRGB 0–1, roughness .1–1, scale 1–8. Zwróć dokładnie JSON schematu. Nie generuj kodu.";
        return new JSONObject().put("model","local").put("messages",new JSONArray().put(new JSONObject().put("role","system").put("content",prompt)).put(new JSONObject().put("role","user").put("content",task))).put("temperature",.1).put("max_tokens",150).put("response_format",new JSONObject().put("type","json_object").put("schema",schema));
    }
}
