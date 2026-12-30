package pl.localagent.ai;

import java.io.File;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONObject;

/** Explicit overrides for a local PBR recipe and one-field edits of verified results. */
final class MaterialChat059 {
    private static final String KEY = "kolor(?:ze|u)?|barw(?:a|e|ie)|szorstkosc(?:i)?|chropowatosc(?:i)?|roughness|"
            + "skal(?:a|e|i)|scale|ziarn(?:o|a|ie)|seed|rozdzielczosc(?:i)?|rozmiar";
    private static final Pattern FIELD = Pattern.compile("\\b("+KEY+")\\b\\s*(?:(?:na\\b|[:=])\\s*)?");
    private static final Pattern CHANGE = Pattern.compile("(?:zmien|ustaw)\\s+("+KEY+")\\s+"
            + "(?:(?:ostatniego )?materialu|(?:ostatniej )?tekstury)(?: pbr)?\\s+na\\s+(.+)");
    private static final String END = "(?=$|\\s|[!?;]|[,.](?![0-9]))";
    private static final String SIZE = "([0-9]{1,5})(?:\\s*[x×]\\s*([0-9]{1,5}))?(?:\\s*(?:px|pikseli|piksele))?";
    private static final Pattern BARE_SIZE = Pattern.compile("(?<![a-z0-9])"+SIZE+END);
    private static final Pattern BARE_COLOR = Pattern.compile("(#[a-f0-9]{6})"+END);
    private static final Pattern INVALID_SIZE = Pattern.compile("\\b[0-9]+(?:\\s*[x×]|\\s*k\\b)|\\b[0-9]{2,}\\b");
    private static final Pattern COLOR = Pattern.compile("(#[a-f0-9]{6}|[a-z]+)"+END);
    private static final Pattern ROUGH = Pattern.compile("([0-9]{1,3}(?:[.,][0-9]{1,3})?)(?:\\s*(%|procent))?"+END);
    private static final Pattern SCALE = Pattern.compile("([0-9]{1,2})"+END);
    private static final Pattern SEED = Pattern.compile("([0-9]{1,10})"+END);
    private static final Pattern RESOLUTION = Pattern.compile(SIZE+END);
    private static final String[][] COLORS = {
        {"czerwon","BD3025"}, {"niebiesk","3766AC"}, {"zielon","38764D"}, {"bial","F0F0EE"},
        {"czarn","17191C"}, {"szar","83878A"}, {"brazow","87502F"}, {"zolt","EFC33F"},
        {"pomaranczow","DF7930"}, {"bezow","CFBEA3"}
    };
    private static final String[] LABELS = {"asfalt", "cegła", "beton", "drewno", "kamień", "metal", "tkanina", "piasek"};
    static final String NO_MATERIAL = "Najpierw utwórz materiał PBR. Potrzebuję zapisanego, sprawdzonego zestawu czterech map.";

    static final class Invalid extends Exception {
        Invalid(String message) { super(message); }
    }

    private static String key(String word) {
        if (word.startsWith("kolor") || word.startsWith("barw")) return "color";
        if (word.startsWith("szorst") || word.startsWith("chrop") || word.startsWith("rough")) return "roughness";
        if (word.startsWith("skal") || word.startsWith("scale")) return "scale";
        if (word.startsWith("ziarn") || word.startsWith("seed")) return "seed";
        return "resolution";
    }

    private static Invalid invalid(String key) {
        switch(key) {
            case "color": return new Invalid("Podaj jeden kolor, np. #8C552D lub zielony.");
            case "roughness": return new Invalid("Podaj jedną szorstkość od 0,1 do 1 lub od 10% do 100%.");
            case "scale": return new Invalid("Podaj jedną skalę wzoru jako liczbę całkowitą od 1 do 8.");
            case "seed": return new Invalid("Podaj jedno ziarno jako liczbę całkowitą od 0 do 2147483647.");
            default: return new Invalid("Wybierz jedną kwadratową teksturę 256, 512 lub 1024 px.");
        }
    }

    private static Pattern pattern(String key) {
        switch(key) {
            case "color": return COLOR;
            case "roughness": return ROUGH;
            case "scale": return SCALE;
            case "seed": return SEED;
            default: return RESOLUTION;
        }
    }

    private static Object value(String key, Matcher match) throws Exception {
        String word = match.group(1);
        switch(key) {
            case "color":
                String rgb = word.startsWith("#") ? word.substring(1) : null;
                if (rgb==null) for (String[] pair : COLORS) {
                    if (word.matches(pair[0]+"(?:y|i|a|e|ym|im|ego|ej|iej|ie)")) {
                        rgb = pair[1];
                        break;
                    }
                }
                if (rgb==null) throw invalid(key);
                JSONArray result = new JSONArray();
                for (int i=0; i<6; i+=2) result.put(Integer.parseInt(rgb.substring(i,i+2),16)/255.0);
                return result;
            case "roughness":
                double roughness = Double.parseDouble(word.replace(',','.'))/(match.group(2)==null?1:100);
                if (roughness>=.1 && roughness<=1) return roughness;
                break;
            case "scale":
                int scale = Integer.parseInt(word);
                if (scale>=1 && scale<=8) return scale;
                break;
            case "seed":
                long seed = Long.parseLong(word);
                if (seed<=Integer.MAX_VALUE) return (int)seed;
                break;
            case "resolution":
                int size = Integer.parseInt(word);
                if ((size==256 || size==512 || size==1024)
                        && (match.group(2)==null || Integer.parseInt(match.group(2))==size)) return size;
                break;
        }
        throw invalid(key);
    }

    static String[] change(String text) {
        Matcher match = CHANGE.matcher(NaturalChat.fold(text).replaceFirst("(?<![ .!?])[ .!?]+$",""));
        return match.matches() ? new String[]{key(match.group(1)),match.group(2)} : null;
    }

    private static void store(JSONObject recipe, Set<String> used, char[] leftover,
                              String key, Matcher match, int start) throws Exception {
        if (!used.add(key)) throw invalid(key);
        recipe.put(key, value(key,match));
        Arrays.fill(leftover, start, match.end(), ' ');
    }

    static JSONObject parse(String text, String kind) throws Exception {
        return MaterialProtocol.validate(controls(text, MaterialProtocol.preset(kind,512,42), false));
    }

    static JSONObject controls(String text, JSONObject recipe, boolean strict) throws Exception {
        String folded = NaturalChat.fold(text);
        Set<String> used = new HashSet<>();
        char[] leftover = folded.toCharArray();
        Matcher field = FIELD.matcher(folded);
        while (field.find()) {
            String key = key(field.group(1));
            Matcher m = pattern(key).matcher(folded).region(field.end(),folded.length());
            if (!m.lookingAt()) throw invalid(key);
            store(recipe,used,leftover,key,m,field.start());
        }
        Matcher color = BARE_COLOR.matcher(new String(leftover));
        while (color.find()) store(recipe,used,leftover,"color",color,color.start());
        String rest = new String(leftover);
        if (rest.indexOf('#')>=0) throw invalid("color");
        Matcher size = BARE_SIZE.matcher(rest);
        while (size.find()) store(recipe,used,leftover,"resolution",size,size.start());
        if (INVALID_SIZE.matcher(new String(leftover)).find()) throw invalid("resolution");
        if (strict && !new String(leftover).replaceAll("\\b(?:i|oraz|o|w|z|ze)\\b|[\\s,;.]","").isEmpty())
            throw new Invalid("Po nazwie szkicu podaj tylko kolor, szorstkość, skalę, ziarno lub rozdzielczość.");
        return recipe;
    }

    static Object controlValue(String key,String text) throws Exception {
        Matcher m = pattern(key).matcher(text);
        if (!m.matches()) throw invalid(key);
        return value(key,m);
    }

    static JSONObject verified(JSONArray history, File root, File previews) throws Invalid {
        try {
            PbrVerify054.Material material = PbrVerify054.readLatest(history,root,previews,false);
            if (material==null || material.seams!=4) throw new Invalid(NO_MATERIAL);
            return MaterialProtocol.validate(material.recipe);
        } catch (Exception e) {
            throw new Invalid(NO_MATERIAL);
        }
    }

    static JSONObject revise(JSONArray history, File root, File previews, String[] change) throws Exception {
        String key = change[0];
        Object updated = controlValue(key,change[1]);
        return MaterialProtocol.validate(verified(history,root,previews).put(key,updated));
    }

    static String label(String kind) {
        return LABELS[Arrays.asList(MaterialProtocol.KINDS).indexOf(kind)];
    }

    static String describe(JSONObject recipe) throws Exception {
        int n = recipe.getInt("resolution");
        StringBuilder color = new StringBuilder("#");
        for (double v : CreativeProtocol.vector(recipe.getJSONArray("color"),0,1))
            color.append(String.format(Locale.ROOT,"%02X",MaterialEngine.byteValue(v)));
        String rough = String.format(Locale.ROOT,"%.3f",recipe.getDouble("roughness")*100)
                .replaceFirst("0+$","").replaceFirst("\\.$","").replace('.',',');
        String kind = label(recipe.getString("kind"));
        return "Wygenerowałem cztery mapy materiału PBR „"+kind+"” "+n+"×"+n+". Kolor "+color
                +", szorstkość "+rough+"%, skala "+Math.round(recipe.getDouble("scale"))+", ziarno "
                +recipe.getInt("seed")+".";
    }
}
