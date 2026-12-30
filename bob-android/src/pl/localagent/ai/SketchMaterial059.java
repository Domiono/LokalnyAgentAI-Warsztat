package pl.localagent.ai;

import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONObject;

/** Derive independent PBR maps from a numbered material in a verified local sketch. */
final class SketchMaterial059 {
    private static final Pattern COMMAND=Pattern.compile(
            "(?:zrob|stworz|przygotuj|wygeneruj|utworz) (?:mi )?(?:teksture|material|mapy) pbr "
            +"(?:dla|do|z) (?:(?:(pierwszego|drugiego|trzeciego) materialu|materialu (?:nr )?([0-9]{1,3})) )?"
            +"(?:ostatniego )?szkicu 3d(?:[ ,;]+(.+))?");
    static final String MISSING="Wybierz materiał istniejący w tym szkicu. Numeracja zaczyna się od 1.";
    static final String SOLID="Ten materiał ma jednolity kolor. Wybierz powierzchnię z wzorem drewna, metalu, kamienia lub tkaniny.";
    static final String ROUGH="Ten materiał ma szorstkość poniżej 10%. Wybierz wartość dla map, np. „szorstkość 12%”.";

    static String[] request(String text) {
        Matcher match=COMMAND.matcher(NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("(?<![ .!?])[ .!?]+$",""));
        if(!match.matches())return null;
        int number=1;
        if("drugiego".equals(match.group(1)))number=2;
        if("trzeciego".equals(match.group(1)))number=3;
        if(match.group(2)!=null)number=Integer.parseInt(match.group(2));
        return new String[]{String.valueOf(number),match.group(3)==null?"":match.group(3)};
    }

    static JSONObject recipe(JSONArray history,String[] source) throws MaterialChat059.Invalid {
        JSONObject anchor=SketchPreview059.latest(history);
        if(anchor==null)throw new MaterialChat059.Invalid(SketchPreview059.EMPTY);
        try {
            JSONArray materials=CreativeProtocol.validate(anchor.getJSONObject("recipe")).getJSONArray("materials");
            int number=Integer.parseInt(source[0]);
            if(number<1||number>materials.length())throw new MaterialChat059.Invalid(MISSING);
            JSONObject material=materials.getJSONObject(number-1);
            String kind=material.getString("texture");
            if("solid".equals(kind))throw new MaterialChat059.Invalid(SOLID);
            // Match the default detail scale, seed and resolution of Bob's Blender script.
            JSONObject result=MaterialProtocol.preset(kind,256,1234)
                    .put("color",SketchEdit059.srgb(material.getJSONArray("color")))
                    .put("roughness",material.getDouble("roughness"));
            MaterialChat059.controls(source[1],result,true);
            if(result.getDouble("roughness")<.1)throw new MaterialChat059.Invalid(ROUGH);
            return MaterialProtocol.validate(result);
        }catch(MaterialChat059.Invalid error) {
            throw error;
        }catch(Exception invalid) {
            throw new MaterialChat059.Invalid(SketchPreview059.INVALID);
        }
    }

    static String note(String[] source) {
        return " Podstawą był materiał nr "+source[0]+" ze szkicu 3D. Szkic pozostaje bez zmian.";
    }
}
