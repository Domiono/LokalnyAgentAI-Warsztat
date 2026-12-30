package pl.localagent.ai;
import org.json.*;
import java.util.Objects;

public final class TestCreativeControls059 {
    private static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    public static void main(String[] args) throws Exception {
        for(String command:new String[]{"Zrób model 3D stołu 120x70x75 cm",
                                        "Zrób lokalnie realistyczny render stołu w Blenderze 120x70x75 cm",
                                        "Wygeneruj fotorealistyczną wizualizację stołu w Blenderze 120x70x75 cm",
                                        "Bez dostępu do internetu, zrób studyjny render stołu w Blenderze 120x70x75 cm",
                                        "Nie używaj GitHuba i wymodeluj stół 120x70x75cm",
                                        "Zrób model 3D stołu, 120x70x75cm, nie wysyłaj na GitHub",
                                        "Wymodeluj stół o wymiarach 1,2 × 0,7 × 0,75 m!",
                                        "Zrób stół w Blenderze 1200X700X750mm",
                                        "Wygeneruj stół do Blendera, wymiary: 120 x 70 x 75 cm."}){
            JSONObject recipe=TemplatePreset.parse(command);
            check(recipe!=null && "table".equals(recipe.getString("name")),command);
            JSONObject top=recipe.getJSONArray("parts").getJSONObject(0);
            JSONArray size=top.getJSONArray("size");
            check(size.getDouble(0)==1.2&&size.getDouble(1)==.7,command);
            check(Math.abs(top.getJSONArray("position").getDouble(2)+size.getDouble(2)/2-.75)<1e-8,command);
            check(TemplatePreset.sizeNote(command).contains("szerokość × głębokość × wysokość"),command);
        }
        check(TemplatePreset.sizeNote("Wymodeluj ławkę").contains("standardowych"),"default");
        for(String suffix:new String[]{"120x70 cm","120x70x75","120cm x 70cm x 75cm","1x0x1m",
                                       "11x54x76 cm","12,001 x 1 x 1 m","10x6x5m","100x70x810cm",
                                       "0.12x0.12x0.149m","1x2x3m i 2x3x4m","1x2x3m, wyślij"}){
            String q="Zrób model 3D stołu "+suffix;
            check(TemplatePreset.parse(q)==null&&TemplatePreset.needsSizeHelp(q),q);
        }
        for(String[] pair:new String[][]{
            {"Zrób realistyczny render szafki w Blenderze","model3d"},
            {"Zrób zdjęcie renderu w Blenderze","image_real"},
            {"Zrób realistyczny render domu","image_real"},
            {"Zrób skrypt do renderu w Blenderze",null},
            {"Zrób realistyczne zdjęcie lasu w SD Turbo","image"},
            {"Zrób szybkie zdjęcie lasu w Z Image Turbo","image_real"},
            {"Zrób portret bez Z-Image","image"},
            {"Zrób zdjęcie parku, nie korzystaj z SD-Turbo","image_real"},
            {"Zrób zdjęcie parku, użyj SD-Turbo zamiast Z-Image","image"},
            {"Użyj SD Turbo i zrób zdjęcie lasu","image"},
            {"Nie używaj Z-Image, zrób zdjęcie parku","image"},
            {"Zrób zdjęcie szybkiego auta","image_real"},
            {"Wygeneruj realistyczną wizualizację domu","image_real"},
            {"Zrób szybkie zdjęcie domu","image"},
            {"Zrób zdjęcie parku, w trybie szybkim","image"},
            {"Zrób szybkie zdjęcie domu bez SD-Turbo","image_real"},
            {"Wygeneruj zdjęcie kamienia SD-Turbo","image"},
            {"Zrób zdjęcie modelu 3D w Blenderze","image_real"},
            {"Zrób teksturę do Blendera","material"},
            {"Wymodeluj drewnianą ławkę","model3d"},
            {"Zrób skrypt w Blenderze",null},
            {"Zrób wizualizację danych",null},
            {"Czy umiesz robić zdjęcia?",null},
            {"Zrób skrypt do generowania zdjęć",null}
        })check(Objects.equals(CreativeIntent.explicit(pair[0]),pair[1]),pair[0]);
        System.out.println("PASS: Blender units and refusal, realistic vs fast images, code separation");
    }
}
