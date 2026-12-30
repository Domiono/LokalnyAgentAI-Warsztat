package pl.localagent.ai;

import java.io.File;
import java.util.Arrays;
import java.util.Iterator;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONObject;

/** Rebuild a known parametric template only after checking every part of the local recipe. */
final class SketchEdit059 {
    private static final Pattern CHANGE=Pattern.compile(
            "(?:zmien|ustaw) (?:mi )?(wymiary|szerokosc|glebokosc|wysokosc|kolor|barwe|material)"
            +" (?:ostatniego )?szkicu 3d(?: na(?: (.+))?)?");
    private static final Pattern COPY=Pattern.compile(
            "(?:uzyj koloru ostatniego materialu pbr do (?:ostatniego )?szkicu"
            +"|przenies kolor ostatniego materialu pbr na (?:ostatni )?szkic) 3d");
    private static final String[] AXES={"szerokosc","glebokosc","wysokosc","wymiary"};
    private static final String[] FIELDS={"width","depth","height"};
    private static final String[] LABELS={"Ławka","Stołek","Stół","Skrzynia","Donica","Słupek","Latarnia","Ogrodzenie","Szafka"};
    static final String CUSTOM="Ten szkic nie odpowiada w całości szablonowi Boba. Zachowałem jego szczegóły bez zmian. "
            +"Możesz zapisać receptę do dalszej edycji.";
    static final String BAD_SIZE="Podaj wymiar w mm, cm lub m. Szerokość od 0,12 do 12 m, głębokość od 0,12 do 5 m, "
            +"wysokość od 0,15 do 8 m. Możesz też wpisać „Zmień wymiary szkicu 3D na 120x70x75 cm”.";
    static final String BAD_SURFACE="Wybierz drewno, metal, kamień lub tkaninę.";
    static final String SAME="Szkic ma już te ustawienia. Nie utworzyłem drugiej kopii.";

    static String[] request(String text) {
        String value=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
        if(COPY.matcher(value).matches())return new String[]{"pbr",""};
        Matcher match=CHANGE.matcher(value);
        return match.matches()?new String[]{match.group(1),match.group(2)==null?"":match.group(2)}:null;
    }

    private static boolean same(Object a,Object b) throws Exception {
        if(a instanceof JSONObject&&b instanceof JSONObject) {
            JSONObject x=(JSONObject)a,y=(JSONObject)b;
            if(x.length()!=y.length())return false;
            Iterator<String> keys=x.keys();
            while(keys.hasNext()) {
                String key=keys.next();
                if(!y.has(key)||!same(x.get(key),y.get(key)))return false;
            }
            return true;
        }
        if(a instanceof JSONArray&&b instanceof JSONArray) {
            JSONArray x=(JSONArray)a,y=(JSONArray)b;
            if(x.length()!=y.length())return false;
            for(int i=0;i<x.length();i++)if(!same(x.get(i),y.get(i)))return false;
            return true;
        }
        if(a instanceof Number&&b instanceof Number)
            return Math.abs(((Number)a).doubleValue()-((Number)b).doubleValue())<=1e-8;
        return a.equals(b);
    }

    static JSONObject specification(JSONObject recipe) throws MaterialChat059.Invalid {
        try {
            JSONArray parts=recipe.getJSONArray("parts"),materials=recipe.getJSONArray("materials");
            JSONObject first=materials.getJSONObject(0),second=materials.getJSONObject(1);
            JSONObject spec=new JSONObject().put("kind",recipe.getString("name"))
                    .put("surface",first.getString("texture"))
                    .put("primary_color",first.getJSONArray("color"))
                    .put("secondary_color",second.getJSONArray("color"));
            for(int axis=0;axis<3;axis++) {
                double low=Double.POSITIVE_INFINITY,high=Double.NEGATIVE_INFINITY;
                for(int i=0;i<parts.length();i++) {
                    JSONObject part=parts.getJSONObject(i);
                    double center=part.getJSONArray("position").getDouble(axis);
                    double half=part.getJSONArray("size").getDouble(axis)/2;
                    low=Math.min(low,center-half);
                    high=Math.max(high,center+half);
                }
                spec.put(FIELDS[axis],Math.rint((high-low)*1e9)/1e9);
            }
            if(same(CreativeTemplates.expand(spec),recipe))return spec;
        }catch(Exception ignored) {
            // A valid hand-built recipe can have a different material structure.
        }
        throw new MaterialChat059.Invalid(CUSTOM);
    }

    private static JSONArray linear(JSONArray srgb) throws Exception {
        JSONArray channels=new JSONArray();
        for(int i=0;i<3;i++) {
            double v=srgb.getDouble(i);
            channels.put(v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4));
        }
        return channels;
    }

    private static String hex(JSONArray channels) throws Exception {
        StringBuilder color=new StringBuilder("#");
        for(int i=0;i<3;i++) {
            double v=channels.getDouble(i);
            double srgb=v<=.0031308?12.92*v:1.055*Math.pow(v,1/2.4)-.055;
            color.append(String.format(Locale.ROOT,"%02X",MaterialEngine.byteValue(srgb)));
        }
        return color.toString();
    }

    private static String surfaceName(String name) {
        switch(name) {
            case "wood":return "Drewno";
            case "metal":return "Metal";
            case "stone":return "Kamień";
            case "fabric":return "Tkanina";
            default:return "Jednolita powierzchnia";
        }
    }

    private static String describe(JSONObject spec,boolean copied) throws Exception {
        String label=LABELS[Arrays.asList(CreativeTemplates.KINDS).indexOf(spec.getString("kind"))];
        StringBuilder size=new StringBuilder();
        for(String field:FIELDS) {
            if(size.length()>0)size.append(" × ");
            size.append(String.format(Locale.ROOT,"%.4f",spec.getDouble(field)*100)
                    .replaceAll("0+$","").replaceAll("\\.$","").replace('.',','));
        }
        return "Nowy szkic 3D. "+label+" "+size+" cm. "+surfaceName(spec.getString("surface"))
                +", kolor bazowy "+hex(spec.getJSONArray("primary_color"))+". "
                +(copied?"Z materiału PBR przeniosłem tylko kolor. ":"")
                +"Poprzedni szkic pozostaje bez zmian.";
    }

    static JSONObject revise(JSONObject recipe,String[] change,JSONArray history,File root,File previews)
            throws Exception {
        JSONObject spec=specification(recipe);
        String key=change[0],value=change[1];
        int axis=Arrays.asList(AXES).indexOf(key);
        if(axis>=0) {
            double[] size=new double[3];
            for(int i=0;i<3;i++)size[i]=spec.getDouble(FIELDS[i]);
            double[] updated=TemplatePreset.resized(size,axis,value);
            if(updated==null)throw new MaterialChat059.Invalid(BAD_SIZE);
            for(int i=0;i<3;i++)spec.put(FIELDS[i],updated[i]);
        } else if(key.equals("material")) {
            String name;
            switch(value) {
                case "drewno":name="wood";break;
                case "metal":name="metal";break;
                case "kamien":name="stone";break;
                case "tkanine":case "tkanina":name="fabric";break;
                default:throw new MaterialChat059.Invalid(BAD_SURFACE);
            }
            spec.put("surface",name);
        } else if(key.equals("pbr")) {
            JSONObject material=MaterialChat059.verified(history,root,previews);
            spec.put("primary_color",linear(material.getJSONArray("color")));
        } else if(key.equals("kolor")||key.equals("barwe")) {
            JSONArray srgb=(JSONArray)MaterialChat059.controlValue("color",value);
            JSONArray named=TemplatePreset.namedColor(value);
            spec.put("primary_color",named!=null?named:linear(srgb));
        } else throw new MaterialChat059.Invalid(SketchPreview059.INVALID);
        if(same(CreativeTemplates.expand(spec),recipe))throw new MaterialChat059.Invalid(SAME);
        return spec;
    }

    static SketchPreview059.Result edit(JSONArray history,File root,File previews,String[] change) {
        JSONObject anchor=SketchPreview059.latest(history);
        if(anchor==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
        try {
            JSONObject recipe=CreativeProtocol.validate(anchor.getJSONObject("recipe"));
            JSONObject spec=revise(recipe,change,history,root,previews);
            return SketchPreview059.present(previews,CreativeTemplates.expand(spec),"studio",
                    describe(spec,change[0].equals("pbr")));
        }catch(MaterialChat059.Invalid invalid) {
            return new SketchPreview059.Result(invalid.getMessage(),null,null);
        }catch(Exception invalid) {
            return new SketchPreview059.Result(SketchPreview059.INVALID,null,null);
        }
    }
}
