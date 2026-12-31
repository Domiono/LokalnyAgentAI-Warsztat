package pl.localagent.ai;
import java.util.regex.*;
/** Explicit asset generation wins over unrelated words such as "błąd".
 * Only a leading creative request is matched, not questions or repairs. */
final class CreativeIntent {
    // The greetings are unambiguous. Match them possessively to avoid recursive backtracking.
    private static final Pattern CREATE=Pattern.compile("^(?:(?:to|a|no|ok|dobrze|prosze|teraz)[, ]++)*+(?:(?:czy )?(?:mozesz|moglbys|moglabys)\\s+(?:mi\\s+)?|chce\\s+(?:(?:abys|zeby|bys)\\s+)?)?(?:zrob(?:ic|isz|il|ila)?|stworz(?:yc|ysz|yl|yla)?|wygeneruj(?:esz)?|wygenerowac|przygotuj|przygotowac|narysuj|namaluj|utworz|zbuduj|generuj|wymodeluj)\\b\\s*");
    private static final Pattern MEDIA=Pattern.compile("\\b(?:zdjec\\w*|fotografi\\w*|fotk\\w*|obraz\\w*|portret\\w*|ilustracj\\w*|render\\w*|(?:foto)?realistycz\\w*\\s+wizualizacj\\w*|kadr\\s+filmowy)\\b");
    private static final Pattern MODEL=Pattern.compile("\\b(?:model\\w*\\s+3d|3d\\s+model\\w*|rekwizyt\\w*)\\b");
    private static final Pattern MATERIAL=Pattern.compile("\\b(?:tekstur\\w*|material\\w*\\s+pbr|pbr)\\b");
    private static final Pattern PROGRAM=Pattern.compile("\\b(?:kod|skrypt|program|programu|aplikacj\\w*|funkcj\\w*|plik\\w*|modul\\w*|narzedz\\w*|generator\\w*)\\b|\\.(?:py|gd|java)\\b");
    private static final Pattern TYPO=Pattern.compile("(?iu)\\bb(?:łąd|lad|ląd)\\s+kobiety\\b");
    private static final Pattern BLENDER=Pattern.compile("\\b(?:w\\s+blenderze|do\\s+blendera)\\b");
    private static final Pattern QUALITY=Pattern.compile("\\b(?:fotorealistycz\\w*|realistycz\\w*|wysokiej\\s+jakosci)\\b");
    private static final Pattern FAST=Pattern.compile("\\b(?:szkic\\w*|szybko|szybki\\w*|tryb\\w*\\s+szybki\\w*)\\b");
    private static final Pattern RENDER=Pattern.compile("(?:render\\w*|(?:foto)?realistycz\\w*\\s+wizualizacj\\w*)");
    static final Pattern ENGINE=Pattern.compile(
        "(?iu)\\b(?:(bez(?:\\s+(?:u[żz]ycia|u[żz]ywania|korzystania\\s+z))?|zamiast|"
        +"nie(?:\\s+(?:u[żz]ywaj|korzystaj\\s+z|wybieraj))?)\\s+)?"
        +"(?:(?:w|przez|z\\s+u[żz]yciem|za\\s+pomoc[ąa]|u[żz]yj)\\s+)?"
        +"(?:(?:model(?:u|em)?|silnik(?:a|u|iem)?|profil(?:u|em)?)\\s+)?"
        +"(?:(sd[-‐‑–\\s]+turbo)|z[-‐‑–\\s]+image(?:[-‐‑–\\s]+turbo)?)\\b");
    static final Pattern LOCAL_ONLY=Pattern.compile(
        "(?iu)\\b(?:lokalnie|offline|prywatnie|"
        +"(?:tylko|wy[łl][ąa]cznie|jedynie)\\s+na\\s+(?:telefonie|komputerze|urz[ąa]dzeniu)|"
        +"(?:bez(?:\\s+(?:u[żz]ycia|u[żz]ywania|korzystania\\s+z|dost[eę]pu\\s+do))?|"
        +"nie\\s+(?:u[żz]ywaj|korzystaj\\s+z))\\s+(?:githuba?|chmury|internetu|sieci|publikacji)|"
        +"(?:bez\\s+po[łl][ąa]czenia|nie\\s+[łl][ąa]cz\\s+si[eę])\\s+z\\s+(?:githubem|internetem|sieci[ąa])|"
        +"(?:bez\\s+(?:wysy[łl]ania|udost[eę]pniania)|nie\\s+(?:wysy[łl]aj|publikuj|udost[eę]pniaj))"
        +"(?:\\s+(?:(?:do|na)\\s+(?:githuba?|chmury)|nigdzie))?)\\b");

    static String engineChoice(String text) {
        String choice=null;
        Matcher hit=ENGINE.matcher(text);
        while(hit.find()) {
            boolean negative=hit.group(1)!=null,sd=hit.group(2)!=null;
            String selected=sd!=negative?"image":"image_real";
            if(choice!=null&&!choice.equals(selected))return "conflict";
            choice=selected;
        }
        return choice;
    }

    static boolean localOnly(String text){return LOCAL_ONLY.matcher(ChatProtocol.folded(text)).find();}
    static String creationTail(String folded){Matcher m=CREATE.matcher(folded);return m.find()?folded.substring(m.end()):null;}
    static String explicit(String text){
        String source=ChatProtocol.folded(text.trim()),t=source;
        for(int i=0;i<3;i++) {
            Matcher option=LOCAL_ONLY.matcher(t);
            if(!option.lookingAt()) {
                option=ENGINE.matcher(t);
                if(!option.lookingAt())break;
            }
            t=t.substring(option.end()).replaceFirst("^[\\s,;]*(?:i\\s+)?","");
        }
        t=CreativeRequest066.candidate(t);
        Matcher cmd=CREATE.matcher(t);
        if(!cmd.find())return null;
        String tail=t.substring(cmd.end());if(ChatProtocol.has(tail,"^(?:zeby|aby|tak\\s+zeby|cos\\s+(?:ze|z)|co\\s+z)\\b"))return ChatProtocol.has(tail,"\\bnie\\s+(?:znik\\w*|przenik\\w*|zacin\\w*|dzial\\w*|wyswietl\\w*|drg\\w*)\\b")?"diagnosis":MEDIA.matcher(tail).find()?"photo_clarify":null;
        int first=Integer.MAX_VALUE;String kind=null;
        Pattern[] ps={MATERIAL,MODEL,MEDIA};String[] kinds={"material","model3d","image_real"};
        for(int i=0;i<ps.length;i++){Matcher m=ps[i].matcher(tail);if(m.find()&&m.start()<first){first=m.start();kind=kinds[i];}}
        if(kind==null) {
            if(!PROGRAM.matcher(tail).find() && (BLENDER.matcher(tail).find() || cmd.group().contains("wymodeluj")))
                return "model3d";
            return null;
        }
        String prefix=tail.substring(0,first).trim();
        if((!prefix.isEmpty()&&prefix.split("\\s+").length>7)||PROGRAM.matcher(prefix).find())return null;
        java.util.List<CreativeRequest066.Hit> hits066=new java.util.ArrayList<>();
        for(int i=0;i<ps.length;i++){Matcher m=ps[i].matcher(tail);if(m.find())hits066.add(new CreativeRequest066.Hit(m.start(),m.end(),kinds[i]));}
        String guard066=CreativeRequest066.ambiguity(tail,hits066);if(guard066!=null)return guard066;
        if(kind.equals("image_real")){
            if(ChatProtocol.has(tail,"\\b(?:blad|bledu|bledy|problem|awari\\w*)\\b")&&ChatProtocol.has(tail,"\\b(?:program\\w*|aplikacj\\w*|ekran\\w*|kod\\w*|plik\\w*)\\b"))return "photo_clarify";
            if(BLENDER.matcher(tail).find()&&RENDER.matcher(tail).region(first,tail.length()).lookingAt())
                return "model3d";
            String engine=engineChoice(source);
            if(engine!=null)return "image".equals(engine)?"image":"image_real";
            if(QUALITY.matcher(tail).find())return "image_real";
            boolean fast=FAST.matcher(prefix).find()||ChatProtocol.has(tail,"\\b(?:w\\s+trybie\\s+szybkim|tryb\\s+szybki)\\b");
            return fast?"image":"image_real";
        }
        return kind;
    }
    static String photoPrompt(String text){return TYPO.matcher(text).replaceAll("blondynki");}
    static boolean nextStep(String text){return ChatProtocol.has(ChatProtocol.folded(text),"\\b(?:co mam (?:zrobic|kliknac)|to znaczy|opisz dokladniej|co dalej|jak to zrobic|gdzie (?:kliknac|wpisac))\\b");}
}
