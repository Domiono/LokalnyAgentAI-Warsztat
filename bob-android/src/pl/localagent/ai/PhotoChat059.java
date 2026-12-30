package pl.localagent.ai;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONObject;

/** Parse data for the existing verified profile. No engine, API or model downloads. */
final class PhotoChat059 {
    static final int EXPORT=316;
    static final String SEED_HELP="Podaj jedno ziarno od 0 do 2147483647 na końcu opisu, np. „Zrób zdjęcie lasu, ziarno 17”.";
    static final String PROMPT_HELP="Opis obrazu musi mieć od 3 do 1000 znaków. Nie skracam go automatycznie.";
    static final String PRIVATE="Opis może zawierać dane prywatne lub klucz. Usuń je i ponów prośbę.";
    static final String UNAVAILABLE="Na komputerze mam lokalny profil SD-Turbo. Nie uruchomiłem innego generatora ani nie wysłałem opisu.";
    static final String NEXT_STEP="Zapisz photo.json pod poprzednią odpowiedzią. Na komputerze wpisz „Wczytaj opis obrazu z pliku photo.json”.";
    static final String IMPORT_HELP="Podaj plik JSON w wybranym projekcie, np. „Wczytaj opis obrazu z pliku photo.json”.";
    static final String INVALID="Nie wczytałem opisu obrazu. Sprawdź UTF-8, wielkość do 8 KiB, profil 512 × 512 i brak danych prywatnych w opisie.";
    private static final Pattern IMPORT=Pattern.compile(
        "(?iu)(?:wczytaj|zaimportuj|otw[óo]rz)\\s+(?:mi\\s+)?(?:lokalnie\\s+)?"
        +"opis\\s+(?:obrazu|zdj[ęe]cia)(?:\\s+z\\s+(?:pliku|projektu))?(?:\\s+(.*))?");
    static final String ENGINE_HELP="Wybierz jeden profil obrazu, SD-Turbo albo Z-Image. W trybie lokalnym obsługuję SD-Turbo.";
    private static final Pattern SEED=Pattern.compile("(?iu)(?<![\\s,;])[\\s,;]+(?:ziarno|seed|z\\s+(?:ziarnem|seedem))\\b\\s*(?:[=:]\\s*|numer\\s+)?([0-9]{1,10})[.!?]?\\z");
    private static final Pattern BAD_SEED=Pattern.compile("(?iu)\\b(?:ziarno|seed|z\\s+(?:ziarnem|seedem))\\b(?=\\s*(?:[0-9=:±+\\-]|numer\\b|$))|[,;]\\s*(?:ziarno|seed)\\b");
    private static final Pattern EMAIL=Pattern.compile("[^\\s@]{1,64}@[a-z0-9._-]{1,192}\\.[a-z]{2,}");
    private static final Pattern PHONE=Pattern.compile("(?<![0-9])(?:\\+?48[ .-]?)?(?:[0-9]{3}[ .-]?){2}[0-9]{3}(?![0-9])");

    final JSONObject recipe;
    final boolean local;
    final String prefix;

    private PhotoChat059(JSONObject value,boolean offline,boolean corrected) {
        recipe=value;
        local=offline;
        prefix=corrected?"Zakładam, że chodzi o zdjęcie blondynki. ":"";
    }

    static JSONObject manual(String prompt,String seedText) throws Exception {
        prompt=prompt.trim();
        if(sensitive(prompt))throw new IOException(PRIVATE);
        int seed;
        try{seed=Integer.parseInt(seedText.trim());}
        catch(NumberFormatException e){throw new IOException("Podaj ziarno od 0 do 2147483647.");}
        return PhotoProtocol.create(prompt,4,seed);
    }

    static byte[] formBytes(JSONObject saved,String prompt,String seedText) throws Exception {
        JSONObject current=manual(prompt,seedText);
        if(saved==null||!current.getString("prompt").equals(saved.opt("prompt"))
                ||!current.get("seed").equals(saved.opt("seed")))
            throw new IOException("Sprawdź formularz i przygotuj zadanie obrazu ponownie.");
        return bytes(new JSONObject().put("kind","local_photo").put("recipe",saved));
    }

    static String importPath(String text) {
        return RecipeImport059.request(text,IMPORT);
    }

    static JSONObject read(InputStream stream) throws Exception {
        JSONObject recipe=RecipeImport059.readData(stream,8192);
        // Validate types before cloning. A JSON round trip could turn 512.0 into 512.
        JSONObject anchor=new JSONObject().put("kind","local_photo").put("recipe",recipe);
        bytes(anchor);
        return anchor;
    }

    static String describe(JSONObject anchor) throws Exception {
        return "Wczytałem lokalny opis obrazu 512 × 512. Ziarno "+anchor.getJSONObject("recipe").getInt("seed")
            +". Nie wysłałem danych ani nie uruchomiłem generatora.";
    }

    private static String trimSeparators(String text) {
        int start=0,end=text.length();
        while(start<end&&" ,;".indexOf(text.charAt(start))>=0)start++;
        while(end>start&&" ,;".indexOf(text.charAt(end-1))>=0)end--;
        return text.substring(start,end);
    }

    private static String clean(String text) {
        text=Normalizer.normalize(text,Normalizer.Form.NFC).replaceAll("[\\s\\p{Z}]+"," ").trim();
        String raw=text;
        text=CreativeIntent.LOCAL_ONLY.matcher(text).replaceAll(" ");
        text=CreativeIntent.ENGINE.matcher(text).replaceAll(" ").replaceAll(" +"," ").trim();
        text=trimSeparators(text.replaceAll(" [.!?]+$",""));
        text=text.replaceAll(" ?[,;][ ,;]*[,;]",",");
        if(CreativeIntent.LOCAL_ONLY.matcher(raw).lookingAt()||CreativeIntent.ENGINE.matcher(raw).lookingAt())
            text=text.replaceFirst("(?iu)^i\\s+","");
        return text;
    }

    static boolean sensitive(String text) {
        // Check the whole message before stripping controls that might occur in an email.
        String raw=ChatProtocol.folded(text).replaceAll("\\p{Cf}","");
        if(PersonalMemory.sensitive(raw)||(raw.indexOf('@')>=0&&EMAIL.matcher(raw).find()))return true;
        for(int i=0;i<raw.length();i++) {
            if(raw.charAt(i)>='0'&&raw.charAt(i)<='9')
                return PHONE.matcher(SEED.matcher(clean(raw)).replaceAll("")).find();
        }
        return false;
    }

    static PhotoChat059 parse(String text) throws IOException {
        String value=clean(text);
        Matcher match=SEED.matcher(value);
        long seed=42;
        if(match.find()) {
            seed=Long.parseLong(match.group(1));
            value=trimSeparators(value.substring(0,match.start()));
        }
        if(seed>Integer.MAX_VALUE||BAD_SEED.matcher(value).find())throw new IOException(SEED_HELP);
        if(sensitive(text))throw new IOException(PRIVATE);
        boolean local=CreativeIntent.localOnly(text);
        String engine=CreativeIntent.engineChoice(ChatProtocol.folded(text));
        if("conflict".equals(engine))throw new IOException(ENGINE_HELP);
        if(local&&"image_real".equals(engine))throw new IOException(UNAVAILABLE);
        String prompt=CreativeIntent.photoPrompt(value);
        if(!StandardCharsets.UTF_8.newEncoder().canEncode(prompt))throw new IOException(PROMPT_HELP);
        try {
            return new PhotoChat059(PhotoProtocol.create(prompt,4,(int)seed),local,!prompt.equals(value));
        }catch(Exception e){throw new IOException(PROMPT_HELP);}
    }

    String summary() {
        return prefix+"Ziarno "+recipe.optInt("seed")+". ";
    }

    String localMessage() {
        return prefix+"Przygotowałem lokalny opis obrazu 512 × 512. Ziarno "+recipe.optInt("seed")
            +". Nie wysłałem danych ani nie uruchomiłem generatora.";
    }

    JSONObject snapshot() throws Exception {
        if(!local)throw new IOException("To nie jest lokalny opis.");
        JSONObject anchor=new JSONObject().put("kind","local_photo")
                .put("recipe",new JSONObject(recipe.toString()));
        bytes(anchor);
        return anchor;
    }

    static byte[] bytes(JSONObject anchor) throws Exception {
        if(anchor==null||!"local_photo".equals(anchor.optString("kind")))
            throw new IOException("Brak lokalnego opisu.");
        JSONObject r=anchor.getJSONObject("recipe");
        if(r.length()!=5||!(r.opt("prompt") instanceof String)
                ||!(r.opt("seed") instanceof Integer)||!(r.opt("steps") instanceof Integer)
                ||!Integer.valueOf(512).equals(r.opt("width"))||!Integer.valueOf(512).equals(r.opt("height")))
            throw new IOException("Nieprawidłowy opis obrazu.");
        String prompt=r.getString("prompt");
        if(sensitive(prompt))throw new IOException(PRIVATE);
        if(!StandardCharsets.UTF_8.newEncoder().canEncode(prompt))throw new IOException(PROMPT_HELP);
        JSONObject verified=PhotoProtocol.create(prompt,r.getInt("steps"),r.getInt("seed"));
        return verified.toString(2).getBytes(StandardCharsets.UTF_8);
    }
}
