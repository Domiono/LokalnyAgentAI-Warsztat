package pl.localagent.ai;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import org.json.JSONObject;

/** Explicit project declarations only. Never load a scene or evaluate project code. */
final class GodotPerformance059 {
    static final String SCOPE="godot_timing059";
    static final String BAD="Nie potwierdziłem ustawień. Wybierz folder z jednoznacznym plikiem project.godot w formacie Godota 4.";
    static final String STALE="Projekt lub konfiguracja się zmieniły. Napisz „Sprawdź wydajność projektu Godot”.";
    static final String FPS="application/run/max_fps", TICKS="physics/common/physics_ticks_per_second",
            STEPS="physics/common/max_physics_steps_per_frame", WIDTH="display/window/size/viewport_width",
            HEIGHT="display/window/size/viewport_height";
    static final String[] KEYS={FPS,TICKS,STEPS,WIDTH,HEIGHT};
    static final String[] NAMES={"Limit FPS","Kroki fizyki na sekundę","Maks. kroków na klatkę",
            "Szerokość widoku","Wysokość widoku"};
    static final String[] TAGS={"","mobile","android","desktop","windows"};
    static final Pattern QUESTION=Pattern.compile("(czy (?:projekt )?godot nadazy z fizyka przy|a przy) ([1-9][0-9]{0,2}) fps");
    static final Pattern HEADER=Pattern.compile("\\[([a-zA-Z0-9_./-]{1,120})\\]");
    static final Pattern KEY=Pattern.compile("[a-zA-Z0-9_./-]{1,200}");
    static final Pattern NUMBER=Pattern.compile("0|[1-9][0-9]{0,5}");

    static final class Request {
        final String topic;
        final int target;
        final boolean follow;
        Request(String t,int fps,boolean f){topic=t;target=fps;follow=f;}
    }
    static Request request(String text,JSONObject prior){
        if(text==null||text.length()>240)return null;
        String t=ResearchPolicy.fold(text).replaceFirst("(?<![ .!?])[ .!?]+$","").replaceAll("[ \\t]+"," ").replaceFirst("^(?:bob,? |prosze )","");
        switch(t){
            case "sprawdz wydajnosc projektu godot": case "sprawdz ustawienia wydajnosci godota":
            case "pokaz parametry wydajnosci w godocie": case "pokaz ustawienia fps i fizyki w godocie":
                return new Request("all",0,false);
            case "jaki mam limit fps w godocie": case "jaki mam limit fps w projekcie":
            case "jaki jest limit fps w projekcie godot": case "sprawdz limit fps w godocie":
                return new Request("fps",0,false);
            case "ile krokow fizyki na sekunde ma projekt godot": case "sprawdz fizyke w project.godot":
                return new Request("physics",0,false);
            case "jaka jest rozdzielczosc widoku w godocie": case "jaka jest rozdzielczosc projektu godot":
                return new Request("size",0,false);
        }
        Matcher m=QUESTION.matcher(t);
        if(m.matches()&&!m.group(1).equals("a przy"))return new Request("physics",Integer.parseInt(m.group(2)),false);
        if(prior==null||!SCOPE.equals(prior.optString("scope"))||!"project_read".equals(prior.optString("kind")))return null;
        if(m.matches())return new Request("physics",Integer.parseInt(m.group(2)),true);
        switch(t){
            case "a jaki limit fps": case "a ile fps": case "a limit fps":
                return new Request("fps",0,true);
            case "a fizyka": case "a ile krokow fizyki": case "a ile krokow fizyki na sekunde":
                return new Request("physics",0,true);
            case "a rozdzielczosc": case "a jaka jest rozdzielczosc": case "a jaki rozmiar widoku":
                return new Request("size",0,true);
        }
        return null;
    }
    static final class Row {
        final int number,line;
        Row(int n,int l){number=n;line=l;}
    }
    static final class Parsed {
        final Map<String,Row> rows=new HashMap<>();
        final Set<String> variants=new HashSet<>();
        boolean hasOverride(String key){
            if(variants.contains(key))return true;
            for(String tag:TAGS)if(!tag.isEmpty()&&rows.containsKey(key+"."+tag))return true;
            return false;
        }
    }
    static void require(boolean valid)throws IOException{if(!valid)throw new IOException(BAD);}
    static Parsed declarations(String source)throws IOException{
        require(source.getBytes(StandardCharsets.UTF_8).length<=80000&&source.indexOf('\0')<0
                &&!Pattern.compile("\\r(?!\\n)").matcher(source).find());
        String text=source.startsWith("\ufeff")?source.substring(1):source;
        Deque<Character> stack=new ArrayDeque<>();
        String section="";
        boolean version=false;
        Set<String> seen=new HashSet<>();
        Parsed data=new Parsed();
        int no=0;
        for(String raw:text.replace("\r\n","\n").split("\n",-1)){
            no++;
            boolean more=!stack.isEmpty(),quote=false,escaped=false;
            for(int i=0;i<raw.length();i++){
                char c=raw.charAt(i);
                if(quote){
                    if(escaped)escaped=false;
                    else if(c=='\\')escaped=true;
                    else if(c=='"')quote=false;
                }else if(c=='"')quote=true;
                else if(c==';'){raw=raw.substring(0,i);break;}
                else if("[({".indexOf(c)>=0){require(stack.size()<64);stack.push(c);}
                else if("])}".indexOf(c)>=0){
                    require(!stack.isEmpty()&&stack.pop()=="[({".charAt("])}".indexOf(c)));
                }
            }
            require(!quote);
            String line=raw.trim();
            if(more||line.isEmpty())continue;
            if(line.startsWith("[")){
                Matcher head=HEADER.matcher(line);
                require(version&&head.matches()&&stack.isEmpty());
                section=head.group(1);
                continue;
            }
            int split=line.indexOf('=');
            require(split>0);
            String key=line.substring(0,split).trim(),value=line.substring(split+1).trim();
            require(!key.isEmpty()&&!value.isEmpty());
            if(section.isEmpty()){
                require(!version&&key.equals("config_version")&&value.equals("5"));
                version=true;
                continue;
            }
            if(!Arrays.asList("application","physics","display").contains(section))continue;
            require(KEY.matcher(key).matches());
            String full=section+"/"+key;
            int dot=full.indexOf('.');
            String base=dot<0?full:full.substring(0,dot),tag=dot<0?"":full.substring(dot+1);
            if(!Arrays.asList(KEYS).contains(base))continue;
            require(seen.add(full)&&(dot<0||!tag.isEmpty())&&stack.isEmpty());
            if(!Arrays.asList(TAGS).contains(tag)){data.variants.add(base);continue;}
            require(NUMBER.matcher(value).matches());
            int number=Integer.parseInt(value);
            require(number>0||base.equals(FPS));
            data.rows.put(full,new Row(number,no));
        }
        require(version&&stack.isEmpty());
        return data;
    }

    static String report(Parsed data,Request req){
        Map<String,Row> rows=data.rows;
        int target=req.target;
        StringBuilder out=new StringBuilder();
        if(target>0){
            if(data.hasOverride(TICKS)||data.hasOverride(STEPS)||!rows.containsKey(TICKS)||!rows.containsKey(STEPS)){
                out.append("Nie wyliczę jednego wyniku. Brakuje wartości bazowych albo istnieją warianty fizyki.\n");
            }else{
                int ticks=rows.get(TICKS).number,maximum=rows.get(STEPS).number,needed=(ticks+target-1)/target;
                out.append("Przy ").append(target).append(" FPS potrzeba do ").append(needed)
                        .append(" kroków na klatkę. Limit wynosi ").append(maximum).append(".\n");
                out.append(needed<=maximum?"Limit wystarcza w tym obliczeniu.\n":"Za mały limit. Fizyka może zwolnić.\n");
                out.append("Zakładam równy czas klatek i normalne tempo gry.\n");
            }
        }
        for(int i=0;i<KEYS.length;i++){
            String topic=i==0?"fps":i<3?"physics":"size";
            if(!"all".equals(req.topic)&&!topic.equals(req.topic))continue;
            String key=KEYS[i];
            for(String tag:TAGS){
                Row row=rows.get(tag.isEmpty()?key:key+"."+tag);
                if(row!=null){
                    String value=row.number==0?"0 (bez limitu w tym polu)":String.valueOf(row.number);
                    out.append(NAMES[i]).append(" (").append(tag.isEmpty()?"baza":tag).append("): ")
                            .append(value).append(" [project.godot:").append(row.line).append("]\n");
                }else if(tag.isEmpty())out.append(NAMES[i]).append(" (baza): brak wpisu.\n");
            }
            if(data.variants.contains(key))out.append(NAMES[i]).append(" ma też inne warianty. Nie ustalam ich priorytetu.\n");
        }
        return out.append("To deklaracje pliku. Pomiar FPS i wybór aktywnych wariantów wymagają uruchomienia gry.").toString();
    }
}
