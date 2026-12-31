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
    private static final String[] LABELS={"Ławka","Stołek","Stół","Skrzynia","Donica","Słupek","Latarnia","Ogrodzenie","Szafka","Krzesło"};
    static final String CUSTOM="Ten szkic nie odpowiada w całości szablonowi Boba. Zachowałem jego szczegóły bez zmian. "
            +"Możesz zapisać receptę do dalszej edycji.";
    static final String BAD_SIZE="Podaj wymiar w mm, cm lub m. Szerokość od 0,12 do 12 m, głębokość od 0,12 do 5 m, "
            +"wysokość od 0,15 do 8 m. Możesz też wpisać „Zmień wymiary szkicu 3D na 120x70x75 cm”.";
    static final String BAD_SURFACE="Wybierz drewno, metal, kamień lub tkaninę.";
    static final String SAME="Szkic ma już te ustawienia. Nie utworzyłem drugiej kopii.";

    static String[] request(String text) {
        String value=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("(?<![ .!?])[ .!?]+$","");
        if(COPY.matcher(value).matches())return new String[]{"pbr",""};
        Matcher match=CHANGE.matcher(value);
        return match.matches()?new String[]{match.group(1),match.group(2)==null?"":match.group(2)}:null;
    }

    static boolean same(Object a,Object b) throws Exception {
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
        ModelMaterial067.Layout layout=ModelMaterial067.recoverLayout(recipe);if(layout!=null)return layout.spec;
        throw new MaterialChat059.Invalid(CUSTOM);
    }

    static JSONArray linear(JSONArray srgb) throws Exception {
        JSONArray channels=new JSONArray();
        for(int i=0;i<3;i++) {
            double v=srgb.getDouble(i);
            channels.put(v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4));
        }
        return channels;
    }

    static JSONArray srgb(JSONArray channels) throws Exception {
        JSONArray rgb=new JSONArray();
        for(int i=0;i<3;i++) {
            double v=channels.getDouble(i);
            rgb.put(Math.min(1.,v<=.0031308?12.92*v:1.055*Math.pow(v,1/2.4)-.055));
        }
        return rgb;
    }

    static String hex(JSONArray channels) throws Exception {
        StringBuilder color=new StringBuilder("#");
        JSONArray rgb=srgb(channels);
        for(int i=0;i<3;i++)
            color.append(String.format(Locale.ROOT,"%02X",MaterialEngine.byteValue(rgb.getDouble(i))));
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

    private static String centimetres(double value) {
        return String.format(Locale.ROOT,"%.4f",value*100)
                .replaceAll("0+$","").replaceAll("\\.$","").replace('.',',');
    }

    private static String dimensions(JSONObject spec) throws Exception {
        StringBuilder size=new StringBuilder();
        for(String field:FIELDS) {
            if(size.length()>0)size.append(" × ");
            size.append(centimetres(spec.getDouble(field)));
        }
        return size+" cm";
    }

    static String summary(JSONObject spec) throws Exception {
        String label=LABELS[Arrays.asList(CreativeTemplates.KINDS).indexOf(spec.getString("kind"))];
        return label+" "+dimensions(spec)+". "+surfaceName(spec.getString("surface"))
                +", kolor bazowy "+hex(spec.getJSONArray("primary_color"))+".";
    }

    private static String describe(JSONObject spec,boolean copied) throws Exception {
        return "Nowy szkic 3D. "+summary(spec)+" "+(copied?"Z materiału PBR przeniosłem tylko kolor. ":"")
                +"Poprzedni szkic pozostaje bez zmian.";
    }

    static String difference(JSONObject before,JSONObject after) throws Exception {
        int count=0,axis=0;
        for(int i=0;i<3;i++)if(!same(before.get(FIELDS[i]),after.get(FIELDS[i]))) {
            count++;axis=i;
        }
        boolean color=!same(before.get("primary_color"),after.get("primary_color"));
        boolean material=!before.getString("surface").equals(after.getString("surface"));
        if(!before.getString("kind").equals(after.getString("kind"))
                ||!same(before.get("secondary_color"),after.get("secondary_color"))
                ||(count>0?1:0)+(color?1:0)+(material?1:0)!=1)
            throw new MaterialChat059.Invalid(SketchPreview059.INVALID);
        if(count==1) {
            String name=new String[]{"Szerokość","Głębokość","Wysokość"}[axis],key=FIELDS[axis];
            return name+" zmieniła się z "+centimetres(before.getDouble(key))+" cm na "
                    +centimetres(after.getDouble(key))+" cm.";
        }
        if(count>0)return "Wymiary zmieniły się z "+dimensions(before)+" na "+dimensions(after)+".";
        if(color)return "Poprzedni kolor bazowy to "+hex(before.getJSONArray("primary_color"))
                +", obecny to "+hex(after.getJSONArray("primary_color"))+".";
        return "Poprzedni materiał to "+surfaceName(before.getString("surface")).toLowerCase(Locale.ROOT)
                +", obecny to "+surfaceName(after.getString("surface")).toLowerCase(Locale.ROOT)+".";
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
        if(same(ModelMaterial067.expandSpec(recipe,spec),recipe))throw new MaterialChat059.Invalid(SAME);
        return spec;
    }

    static SketchPreview059.Result edit(JSONArray history,File root,File previews,String[] change) {
        JSONObject anchor=SketchPreview059.latest(history);
        if(anchor==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
        try {
            JSONObject recipe=CreativeProtocol.validate(anchor.getJSONObject("recipe"));
            JSONObject spec=revise(recipe,change,history,root,previews);
            String previous=LocalBlender059.revision(anchor);
            SketchPreview059.Result result=SketchPreview059.present(previews,ModelMaterial067.expandSpec(recipe,spec),"studio",
                    describe(spec,change[0].equals("pbr")));
            if(result.anchor!=null)result.anchor.put("previous_sketch",previous);
            return result;
        }catch(MaterialChat059.Invalid invalid) {
            return new SketchPreview059.Result(invalid.getMessage(),null,null);
        }catch(Exception invalid) {
            return new SketchPreview059.Result(SketchPreview059.INVALID,null,null);
        }
    }
}
