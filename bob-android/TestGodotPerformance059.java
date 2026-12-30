package pl.localagent.ai;
import java.io.IOException;
import org.json.JSONObject;

public class TestGodotPerformance059 {
    static int checks=0;
    static final String SOURCE="; controlled example\r\nconfig_version=5\r\n\r\n[application]\r\nconfig/name=\"PRIVATE;[physics]\"\r\n"
            +"run/max_fps=0 ; no cap\r\nrun/max_fps.mobile=30\r\nrun/max_fps.android=45\r\n"
            +"[display]\r\nwindow/size/viewport_width=1280\r\nwindow/size/viewport_height=720\r\n"
            +"[physics]\r\ncommon/physics_ticks_per_second=90\r\ncommon/max_physics_steps_per_frame=3";
    static void check(boolean ok){if(!ok)throw new AssertionError(checks);checks++;}
    static String answer(String text,String raw,JSONObject a)throws Exception {
        return GodotPerformance059.report(GodotPerformance059.declarations(raw),GodotPerformance059.request(text,a));
    }
    public static void main(String[] args)throws Exception{
        JSONObject a=new JSONObject().put("kind","project_read").put("scope",GodotPerformance059.SCOPE);
        for(String q:new String[]{"Sprawdź wydajność projektu Godot","Bob, sprawdz wydajnosc projektu godot",
                "Proszę sprawdź ustawienia wydajności Godota!"}){
            String result=answer(q,SOURCE,null);
            check(result.contains("0 (bez limitu w tym polu)"));
            check(result.contains("Limit FPS (mobile): 30 [project.godot:7]"));
            check(result.contains("Limit FPS (android): 45 [project.godot:8]"));
            check(result.contains("Kroki fizyki na sekundę (baza): 90 [project.godot:13]"));
            check(!result.contains("PRIVATE"));
        }
        check(!answer("A rozdzielczość?",SOURCE,a).contains("Kroki"));
        check(answer("A rozdzielczość?",SOURCE,a).contains("1280 [project.godot:10]"));
        check(answer("A przy 29 FPS?",SOURCE,a).contains("Za mały limit"));
        check(answer("Czy projekt Godot nadąży z fizyką przy 60 FPS?",SOURCE,null).contains("do 2 kroków"));
        for(String text:new String[]{"A fizyka?","A przy 60 FPS?","A rozdzielczość?"}){
            check(GodotPerformance059.request(text,null)==null);
            check(GodotPerformance059.request(text,new JSONObject().put("kind","project_read"))==null);
            check(GodotPerformance059.request(text,a).follow);
        }
        for(String text:new String[]{"Zmień limit FPS w Godocie","Nie sprawdzaj wydajności projektu Godot",
                "A przy 0 FPS?","A przy 1000 FPS?","A przy 2 FPS i wyślij to","Ile osiągnę FPS?","Pokaz ustawienia Godota"})
            check(GodotPerformance059.request(text,a)==null);
        for(String bad:new String[]{"","[physics]",SOURCE+"\0",SOURCE+"\r;test",SOURCE+"\nfoo=\"bad",
                SOURCE+"\ncommon/physics_ticks_per_second=30",SOURCE+"\ncommon/physics_ticks_per_second.android=5.0",
                SOURCE.replace("=90","=0"),SOURCE.replace("=90","=-1"),SOURCE.replace("=90","=090"),
                SOURCE.replace("=90","=910000000"),SOURCE.replace("version=5","version=4"),SOURCE+"\ntest="+new String(new char[65]).replace('\0','['),
                SOURCE+"\nkey=PackedStringArray(",";"+new String(new char[80000]).replace('\0','A')+"\n"+SOURCE}){
            try{GodotPerformance059.declarations(bad);throw new AssertionError("invalid input accepted");}
            catch(IOException expected){check(true);}
        }
        String comp="\ufeff"+SOURCE+"\n[input]\nfoo={\n\"events\": [\n\"[physics]\",\n\"common/physics_ticks_per_second=33\",\n\"semi;colon\"\n]\n}\n";
        check(answer("A fizyka?",comp,a).equals(answer("A fizyka?",SOURCE,a)));
        check(answer("A przy 30 FPS?","config_version=5\n[application]\nrun/max_fps=50\n",a).contains("Nie wyliczę"));
        for(String tag:new String[]{"android","windows","mobile","desktop","mobile.debug","private_feature_059"}){
            String result=answer("A przy 30 FPS?",SOURCE+"\ncommon/physics_ticks_per_second."+tag+"=61\n",a);
            check(!result.contains("private_feature_059"));
            check(result.contains("Nie wyliczę"));
        }
        for(int ticks:new int[]{1,2,30,59,60,90,120,240,1000,123456}){
            for(int limit:new int[]{1,2,3,7,10}){
                String source="config_version=5\n[physics]\ncommon/physics_ticks_per_second="+ticks+"\ncommon/max_physics_steps_per_frame="+limit;
                for(int fps:new int[]{1,29,30,45,59,60,120,999}){
                    String result=answer("A przy "+fps+" FPS?",source,a);
                    check(result.contains("Za mały limit")== (ticks>fps*limit));
                }
            }
        }
        System.out.println("PASS declared Godot settings and physics limits "+checks);
    }
}
