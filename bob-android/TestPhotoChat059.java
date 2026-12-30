package pl.localagent.ai;

import java.io.IOException;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

/** Classpath-only tests. No network, Android UI, model download or generation. */
public final class TestPhotoChat059 {
    private static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    private static void reject(String text,String expected) throws Exception {
        try {
            PhotoChat059.parse(text);
            throw new AssertionError("Unexpectedly accepted a rejected request");
        } catch(IOException e) {
            check(expected.equals(e.getMessage()),e.getMessage());
        }
    }

    private static void invalid(JSONObject anchor,String key,Object value) throws Exception {
        JSONObject bad=new JSONObject(anchor.toString());
        bad.getJSONObject("recipe").put(key,value);
        try {
            PhotoChat059.bytes(bad);
            throw new AssertionError("Unexpectedly exported "+key);
        } catch(IOException accepted) {}
    }

    private static void manualTests() throws Exception {
        String prompt="Latarnia o zmierzchu, północne wybrzeże";
        JSONObject saved=PhotoChat059.manual(prompt,"17");
        byte[] raw=PhotoChat059.formBytes(saved,prompt,"17");
        JSONObject exported=new JSONObject(new String(raw,StandardCharsets.UTF_8));
        check(exported.getInt("seed")==17&&prompt.equals(exported.getString("prompt")),"manual export");
        for(String[] pair:new String[][]{{"Rynek","17"},{prompt,"18"},{prompt,"wrong"},{"test@example.invalid","17"}}) {
            try {
                PhotoChat059.formBytes(saved,pair[0],pair[1]);
                throw new AssertionError("changed request accepted");
            } catch(IOException expected) {}
        }
        saved.put("width",511);
        try {
            PhotoChat059.formBytes(saved,prompt,"17");
            throw new AssertionError("wrong profile accepted");
        } catch(IOException expected) {}
    }

    private static void importTests() throws Exception {
        check("Zdjęcia/Makro 1.json".equals(PhotoChat059.importPath(
                "Wczytaj opis zdjęcia z pliku „Zdjęcia/Makro 1.json”")),"project path");
        check(PhotoChat059.importPath("Wczytaj receptę 3D z pliku recipe.json")==null,"other command");
        JSONObject draft=PhotoChat059.parse("Wygeneruj lokalnie zdjęcie lasu, seed=17").snapshot();
        String text=new String(PhotoChat059.bytes(draft),StandardCharsets.UTF_8);
        JSONObject saved=PhotoChat059.read(new ByteArrayInputStream(("\ufeff"+text).getBytes(StandardCharsets.UTF_8)));
        check(PhotoChat059.describe(saved).contains("Ziarno 17."),"seed after transfer");
        check(saved.getJSONObject("recipe").getString("prompt").equals("Wygeneruj zdjęcie lasu"),"prompt after transfer");
        for(String invalid:new String[]{"",text+"true","{\"seed\":7,"+text.substring(1),
                "{\"command\":\"unused\","+text.substring(1),text.replace("17","17.0"),
                text.replace("512","513"),text.replace("lasu","test@example.invalid"),
                new String(new char[8192]).replace('\0',' ')+text}) {
            boolean refused=false;
            try{PhotoChat059.read(new ByteArrayInputStream(invalid.getBytes(StandardCharsets.UTF_8)));}
            catch(Exception e){refused=true;}
            check(refused,"invalid imported recipe");
        }
    }

    public static void main(String[] args) throws Exception {
        StringBuilder repetitions=new StringBuilder();
        for(int i=0;i<2500;i++)repetitions.append("no ");
        check("image_real".equals(CreativeIntent.explicit(repetitions+"zrób zdjęcie lasu")),"long greeting");
        String repeated=new String(new char[7500]).replace('\0',',');
        check("Zrób zdjęcie, lasu".equals(PhotoChat059.parse("Zrób zdjęcie"+repeated+" lasu")
                .recipe.getString("prompt")),"repeated punctuation");
        importTests();
        manualTests();
        String[][] cases={
            {"Nie używaj GitHuba, "," z ziarnem 7","7"},
            {"Bez dostępu do internetu, "," z ziarnem numer 37.","37"},
            {"Bez korzystania z sieci, "," z ziarnem 123456789","123456789"},
            {"Nie łącz się z internetem i ",", seed 15","15"},
            {"",", nie wysyłaj na GitHub","42"},
            {"",", wyłącznie na urządzeniu, seed 17","17"},
            {"",", z ziarnem 17, wyłącznie na telefonie.","17"},
            {"",", jedynie na komputerze","42"},
            {"Lokalnie, ",", ziarno 17.","17"},
            {""," bez wysyłania do GitHuba, seed=0","0"},
            {"Offline ",", ziarno: 2147483647","2147483647"},
            {""," ziarno numer 123456789, tylko na telefonie","123456789"},
            {"",", seed 009, nie udostępniaj.","9"},
            {""," bez chmury","42"},
            {""," prywatnie","42"}
        };
        for(String[] pair:cases) {
            String text=pair[0]+"Zrób zdjęcie lasu"+pair[1];
            check("image_real".equals(CreativeIntent.explicit(text)),text);
            PhotoChat059 parsed=PhotoChat059.parse(text);
            check(parsed.local&&parsed.recipe.getInt("seed")==Integer.parseInt(pair[2]),text);
            check(parsed.recipe.getString("prompt").equals("Zrób zdjęcie lasu"),text);
            JSONObject snapshot=parsed.snapshot();
            parsed.recipe.put("seed",-1);
            JSONObject copy=new JSONObject(new String(PhotoChat059.bytes(snapshot),StandardCharsets.UTF_8));
            check(copy.getInt("seed")==Integer.parseInt(pair[2]),"independent copy");
            check(copy.getInt("width")==512&&copy.getInt("height")==512&&copy.getInt("steps")==4,"profile");
        }
        for(String text:new String[]{
            "Zrób zdjęcie lasu lokalnie, bez Z-Image, z ziarnem 17",
            "Zrób zdjęcie lasu z ziarnem 17, za pomocą SD Turbo, bez GitHuba",
            "Zrób zdjęcie lasu, użyj SD-Turbo zamiast Z-Image, lokalnie, ziarno 17",
            "Nie używaj Z Image Turbo, zrób zdjęcie lasu, tylko na telefonie, ziarno 17",
            "Użyj SD Turbo i zrób zdjęcie lasu, lokalnie z ziarnem 17",
            "Zrób zdjęcie lasu, z użyciem silnika SD-Turbo, ziarno 17, bez wysyłania",
            "Zrób zdjęcie lasu, nie korzystaj z modelu Z‑Image, prywatnie, ziarno 17",
        }) {
            check("image".equals(CreativeIntent.explicit(text)),text);
            PhotoChat059 draft=PhotoChat059.parse(text);
            check(draft.local&&draft.recipe.getInt("seed")==17,text);
            check("Zrób zdjęcie lasu".equalsIgnoreCase(draft.recipe.getString("prompt")),text);
        }
        check(PhotoChat059.parse("Zrób zdjęcie stołu z ziarnem kawy").recipe.optString("prompt")
                .contains("z ziarnem kawy"),"coffee without control");
        check(!PhotoChat059.parse("Zrób zdjęcie chmury").local,"remote default");
        check(PhotoChat059.parse("Zrób zdjęcie przedstawiające ziarno kawy").recipe.optString("prompt").contains("ziarno kawy"),"coffee");
        String prefix="Zrób zdjęcie lasu, ";
        for(String suffix:new String[]{"ziarno -5","ziarno","ziarno 2147483648","seed 7.3","seed 1, ziarno 2","ziarno 3, z lotu ptaka"})
            reject(prefix+suffix,PhotoChat059.SEED_HELP);
        reject(prefix+"z ziarnem -3",PhotoChat059.SEED_HELP);
        reject(prefix+"z ziarnem 1, ziarno 7",PhotoChat059.SEED_HELP);
        reject(prefix+"test@sd-turbo.invalid",PhotoChat059.PRIVATE);
        reject(prefix+"test@lokalnie.invalid",PhotoChat059.PRIVATE);
        reject(prefix+"offline Z Image Turbo",PhotoChat059.UNAVAILABLE);
        reject(prefix+"tylko na telefonie, nie używaj SD Turbo",PhotoChat059.UNAVAILABLE);
        reject(prefix+"bez SD-Turbo i bez Z-Image",PhotoChat059.ENGINE_HELP);
        reject(prefix+"w SD-Turbo i Z-Image",PhotoChat059.ENGINE_HELP);
        reject(prefix+"użyj SD Turbo, bez SD Turbo",PhotoChat059.ENGINE_HELP);
        reject(prefix+"lokalnie, Z-Image zamiast Z-Image",PhotoChat059.ENGINE_HELP);
        reject(prefix+new String(new char[1000]).replace('\0','x'),PhotoChat059.PROMPT_HELP);
        reject(prefix+"test@example.invalid",PhotoChat059.PRIVATE);
        reject(prefix+"+48 000 000 000",PhotoChat059.PRIVATE);
        reject(prefix+"token test",PhotoChat059.PRIVATE);
        reject(prefix+"lokalnie bez SD-Turbo",PhotoChat059.UNAVAILABLE);
        reject(prefix+"offline Z-Image",PhotoChat059.UNAVAILABLE);
        JSONObject anchor=PhotoChat059.parse("Zrób lokalnie zdjęcie skrzyni").snapshot();
        invalid(anchor,"height",512.0);
        invalid(anchor,"width",1);
        invalid(anchor,"seed",true);
        invalid(anchor,"other","field");
        invalid(anchor,"prompt","test@example.invalid");
        invalid(anchor,"prompt",5);
        invalid(anchor,"steps",8);
        System.out.println("PASS: photo drafts, local-only intent, explicit seed, privacy filters and strict JSON");
    }
}
