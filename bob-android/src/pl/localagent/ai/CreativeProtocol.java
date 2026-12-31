package pl.localagent.ai;
import org.json.*;
import java.util.*;
import java.io.IOException;

final class CreativeProtocol {
    static final String[] SHAPES={"box","cylinder","sphere","cone","torus"},TEXTURES={"solid","wood","stone","metal","fabric"};
    static JSONObject object(JSONObject props)throws Exception{
        JSONArray required=new JSONArray();Iterator<String> iterator=props.keys();while(iterator.hasNext())required.put(iterator.next());
        return new JSONObject().put("type","object").put("properties",props).put("required",required).put("additionalProperties",false);
    }
    static JSONObject type(String t)throws Exception{return new JSONObject().put("type",t);}
    static JSONObject num(double low,double high)throws Exception{return type("number").put("minimum",low).put("maximum",high);}
    static JSONObject vec(double low,double high)throws Exception{return type("array").put("items",num(low,high)).put("minItems",3).put("maxItems",3);}
    static JSONObject schema()throws Exception{
        JSONObject mats=object(new JSONObject().put("id",type("string")).put("color",vec(0,1)).put("roughness",num(.05,1)).put("metallic",num(0,1)).put("texture",type("string").put("enum",new JSONArray(Arrays.asList(TEXTURES)))));
        JSONObject parts=object(new JSONObject().put("name",type("string")).put("shape",type("string").put("enum",new JSONArray(Arrays.asList(SHAPES)))).put("position",vec(-20,20)).put("size",vec(.015,20)).put("rotation",vec(-180,180)).put("material",type("string")).put("bevel",num(0,.2)));
        return object(new JSONObject().put("name",type("string")).put("materials",type("array").put("minItems",1).put("maxItems",8).put("items",mats)).put("parts",type("array").put("minItems",1).put("maxItems",10).put("items",parts)));
    }
    static JSONObject request(String task,String error)throws Exception{
        if(task.length()<3||task.length()>1200)throw new IOException("Opisz prosty rekwizyt (3–1200 znaków).");
        String prompt="Projektant prostych cywilnych rekwizytów 3D do gry. Wygeneruj jeden JSON. Metry, oś Z w górę, position to środek, size pełne wymiary XYZ, rotation stopnie XYZ. 4–8 dobrze spasowanych brył, maksymalnie 10, realistyczne wymiary. Nazwy ASCII bez spacji. Kolory RGB 0–1, roughness .05–1, metallic 0–1, bevel 0 lub 0.003–0.01 m, mniejszy niż 30% najmniejszego wymiaru. Wszystkie materiały użyte. Nie generuj kodu ani ścieżek.";
        JSONArray messages=new JSONArray().put(new JSONObject().put("role","system").put("content",prompt)).put(new JSONObject().put("role","user").put("content",task+(error.isEmpty()?"":"\nPopraw odrzuconą receptę: "+error.substring(0,Math.min(error.length(),300)))));
        return new JSONObject().put("model","local").put("messages",messages).put("temperature",.2).put("max_tokens",1700).put("response_format",new JSONObject().put("type","json_object").put("schema",schema()));
    }
    static void keys(JSONObject obj,String... names)throws Exception{
        Set<String> seen=new HashSet<>();Iterator<String> it=obj.keys();while(it.hasNext())seen.add(it.next());
        if(!seen.equals(new HashSet<>(Arrays.asList(names))))throw new IOException("Nieprawidłowe pola recepty.");
    }
    static String id(Object x)throws Exception{if(!(x instanceof String)||!((String)x).matches("[A-Za-z0-9_-]{1,36}"))throw new IOException("Nieprawidłowa nazwa.");return (String)x;}
    static double number(Object x,double lo,double hi)throws Exception{if(!(x instanceof Number))throw new IOException("Oczekiwano liczby.");double v=((Number)x).doubleValue();if(!Double.isFinite(v)||v<lo||v>hi)throw new IOException("Liczba poza zakresem.");return v;}
    static double[] vector(JSONArray a,double lo,double hi)throws Exception{if(a.length()!=3)throw new IOException("Oczekiwano XYZ.");double[] r=new double[3];for(int i=0;i<3;i++)r[i]=number(a.get(i),lo,hi);return r;}
    static JSONObject normalizeModel(JSONObject recipe)throws Exception{
        JSONArray parts=recipe.optJSONArray("parts");
        if(parts!=null)for(int i=0;i<parts.length();i++){
            JSONObject p=parts.optJSONObject(i);if(p==null)continue;
            double[] dims=vector(p.getJSONArray("size"),.015,20);Object b=p.get("bevel");
            if(b instanceof Number){double v=((Number)b).doubleValue();if(Double.isFinite(v)&&v>=0)p.put("bevel",Math.min(v,Math.min(.2,Math.min(dims[0],Math.min(dims[1],dims[2]))*.30)));}
        }
        return validate(recipe);
    }
    static JSONObject validate(JSONObject recipe)throws Exception{
        keys(recipe,"name","materials","parts");id(recipe.get("name"));JSONArray mats=recipe.getJSONArray("materials"),parts=recipe.getJSONArray("parts");
        if(mats.length()<1||mats.length()>8||parts.length()<1||parts.length()>40)throw new IOException("Za dużo części lub materiałów.");
        Set<String> materialIds=new HashSet<>(),filenames=new HashSet<>(),used=new HashSet<>(),partNames=new HashSet<>();
        for(int i=0;i<mats.length();i++){
            JSONObject m=mats.getJSONObject(i);keys(m,"id","color","roughness","metallic","texture");
            String key=id(m.get("id"));
            if(!filenames.add(key.toLowerCase(Locale.ROOT))||!Arrays.asList(TEXTURES).contains(m.get("texture")))
                throw new IOException("Nieznany lub powtórzony materiał.");
            materialIds.add(key);
            vector(m.getJSONArray("color"),0,1);number(m.get("roughness"),.05,1);number(m.get("metallic"),0,1);
        }
        for(int i=0;i<parts.length();i++){
            JSONObject p=parts.getJSONObject(i);if(p.has("uv_phase_index")){keys(p,"name","shape","position","size","rotation","material","bevel","uv_phase_index");Object phaseValue=p.get("uv_phase_index");double phase=number(phaseValue,0,39);if(!(phaseValue instanceof Integer||phaseValue instanceof Long)||phase!=Math.rint(phase))throw new IOException("Nieprawidłowa faza UV.");}else keys(p,"name","shape","position","size","rotation","material","bevel");
            if(!partNames.add(id(p.get("name")))||!Arrays.asList(SHAPES).contains(p.get("shape"))||!materialIds.contains(p.get("material")))throw new IOException("Nieznany kształt/materiał lub nazwa.");
            used.add(p.getString("material"));vector(p.getJSONArray("position"),-20,20);vector(p.getJSONArray("rotation"),-180,180);double[] s=vector(p.getJSONArray("size"),.015,20);
            number(p.get("bevel"),0,Math.min(.2,Math.min(s[0],Math.min(s[1],s[2]))*.45));
        }
        if(!used.equals(materialIds))throw new IOException("Każdy materiał musi być użyty.");
        return recipe;
    }
}
