package pl.localagent.ai;
import java.util.regex.*;
/** Explicit asset generation wins over unrelated words such as "błąd".
 * Only a leading creative request is matched, not questions or repairs. */
final class CreativeIntent {
    private static final Pattern CREATE=Pattern.compile("^(?:(?:to|a|no|ok|dobrze|prosze|teraz)[, ]+)*(?:(?:czy )?(?:mozesz|moglbys|moglabys)\\s+(?:mi\\s+)?|chce\\s+(?:(?:abys|zeby|bys)\\s+)?)?(?:zrob(?:ic|isz|il|ila)?|stworz(?:yc|ysz|yl|yla)?|wygeneruj(?:esz)?|wygenerowac|przygotuj|przygotowac|narysuj|namaluj|utworz|zbuduj|generuj|wymodeluj)\\b\\s*");
    private static final Pattern MEDIA=Pattern.compile("\\b(?:zdjec\\w*|fotografi\\w*|fotk\\w*|obraz\\w*|portret\\w*|ilustracj\\w*|render\\w*|(?:foto)?realistycz\\w*\\s+wizualizacj\\w*|kadr\\s+filmowy)\\b");
    private static final Pattern MODEL=Pattern.compile("\\b(?:model\\w*\\s+3d|3d\\s+model\\w*|rekwizyt\\w*)\\b");
    private static final Pattern MATERIAL=Pattern.compile("\\b(?:tekstur\\w*|material\\w*\\s+pbr|pbr)\\b");
    private static final Pattern PROGRAM=Pattern.compile("\\b(?:kod|skrypt|program|programu|aplikacj\\w*|funkcj\\w*|plik\\w*|modul\\w*|narzedz\\w*|generator\\w*)\\b|\\.(?:py|gd|java)\\b");
    private static final Pattern TYPO=Pattern.compile("(?iu)\\bb(?:łąd|lad|ląd)\\s+kobiety\\b");
    private static final Pattern BLENDER=Pattern.compile("\\b(?:w\\s+blenderze|do\\s+blendera)\\b");
    private static final Pattern QUALITY=Pattern.compile("\\b(?:fotorealistycz\\w*|realistycz\\w*|z-image(?:-turbo)?|wysokiej\\s+jakosci)\\b");
    private static final Pattern FAST=Pattern.compile("\\b(?:szkic\\w*|szybko|szybki\\w*|tryb\\w*\\s+szybki\\w*)\\b");
    private static final Pattern SD=Pattern.compile("\\bsd-turbo\\b");
    static final Pattern LOCAL_ONLY=Pattern.compile(
        "(?iu)\\b(?:lokalnie|offline|prywatnie|tylko\\s+na\\s+(?:telefonie|komputerze)|"
        +"bez\\s+(?:githuba?|chmury|internetu|sieci|publikacji|"
        +"(?:wysy[łl]ania|udost[eę]pniania)(?:\\s+do\\s+(?:githuba?|chmury))?)|"
        +"nie\\s+(?:wysy[łl]aj|publikuj|udost[eę]pniaj)(?:\\s+do\\s+(?:githuba?|chmury))?)\\b");
    static boolean localOnly(String text){return LOCAL_ONLY.matcher(ChatProtocol.folded(text)).find();}
    static String explicit(String text){
        String t=ChatProtocol.folded(text.trim());
        if(LOCAL_ONLY.matcher(t).lookingAt())
            t=LOCAL_ONLY.matcher(t).replaceAll(" ").replaceAll("^[ ,;]+|[ ,;]+$","");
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
        if(kind.equals("image_real")){
            if(ChatProtocol.has(tail,"\\b(?:blad|bledu|bledy|problem|awari\\w*)\\b")&&ChatProtocol.has(tail,"\\b(?:program\\w*|aplikacj\\w*|ekran\\w*|kod\\w*|plik\\w*)\\b"))return "photo_clarify";
            // "zdjęcie szybkiego auta" describes a subject rather than an engine.
            if(ChatProtocol.has(tail,"\\b(?:bez|nie)\\s+sd-turbo\\b"))return "image_real";
            if(SD.matcher(tail).find())return "image";
            if(QUALITY.matcher(tail).find())return "image_real";
            boolean fast=FAST.matcher(prefix).find()||ChatProtocol.has(tail,"\\b(?:w\\s+trybie\\s+szybkim|tryb\\s+szybki)\\b");
            return fast?"image":"image_real";
        }
        return kind;
    }
    static String photoPrompt(String text){return TYPO.matcher(text).replaceAll("blondynki");}
    static boolean nextStep(String text){return ChatProtocol.has(ChatProtocol.folded(text),"\\b(?:co mam (?:zrobic|kliknac)|to znaczy|opisz dokladniej|co dalej|jak to zrobic|gdzie (?:kliknac|wpisac))\\b");}
}
