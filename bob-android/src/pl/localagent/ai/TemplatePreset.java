package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Narrow, deterministic preset requests. No LLM-generated tool instructions or code. */
final class TemplatePreset {
    private static final String[] KINDS={"bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet","chair"};
    private static final String[] NOUN={"lawk(?:a|e|i|o|ami)?","stol(?:ek|ka|ki|ku)","stol(?:u|em|y|ow)?","skrzyni(?:a|e|i)?","donic(?:a|e|y|zka|zke|zki)","slup(?:ek|ka|ki|ku)","latarni(?:a|e|i)?","ogrodzeni(?:e|a|u)","szafk(?:a|e|i)","krzesl(?:o|a|u|e|em|ami)?"};
    private static final double[][] SIZES={{1.5,.52,.86},{.38,.38,.45},{1.2,.7,.75},{.6,.4,.35},{.45,.45,.5},{.18,.18,.9},{1.2,.4,3.8},{1.8,.12,1.1},{.8,.4,.85},{.46,.52,.85}};
    private static final String[] MAT={"drewn(?:o|a|ian\\w*)","metal(?:u|owy|owa|owej|owe|owego|owa\\w*)?","kamien(?:ia|ny|na|nej|ne|nego)?","tkanin(?:a|y|e)"};
    private static final String[] SURF={"wood","metal","stone","fabric"};
    private static final String[] COLORS={"czerwon\\w*","niebiesk\\w*","zielon\\w*","czarn\\w*","bial\\w*","brazow\\w*","szar\\w*"};
    private static final double[][] RGB={{.55,.055,.04},{.055,.15,.55},{.06,.40,.16},{.035,.035,.035},{.88,.88,.84},{.31,.16,.07},{.37,.38,.39}};
    private static final String OTHER="(?:to|a|no|ok|dobrze|prosze|teraz|czy|mozesz|moglbys|moglabys|mi|chce|abys|zeby|bys|zrob(?:ic|isz|il|ila)?|stworz(?:yc|ysz|yl|yla)?|wygeneruj(?:esz)?|wygenerowac|przygotuj|przygotowac|utworz|zbuduj|generuj|wymodeluj|render|renderu|wizualizacj[aei]|(?:foto)?realistyczn(?:y|a|e|ego|ej)|studyjn(?:y|a|e|ego|ej)|w|blenderze|blendera|do|model(?:u)?|3d|rekwizyt(?:u)?|prosty|prosta|proste|prostego|prostej|parkow\\w*|kolor(?:ze|u)?|z|drewna|metalu|kamienia)";
    private static final String NUMBER="([0-9]{1,5}(?:[.,][0-9]{1,3})?)";
    private static final String SEP="\\s*[x×]\\s*";
    private static final Pattern SINGLE=Pattern.compile(NUMBER+"\\s*(mm|cm|m)");
    private static final String TRIPLE=NUMBER+SEP+NUMBER+SEP+NUMBER+"\\s*(mm|cm|m)";
    private static final Pattern SIZE=Pattern.compile(
        "(?:\\s+|,\\s*)(?:(?:o\\s+wymiarach|wymiary|rozmiar)\\s*:?\\s*)?"+TRIPLE+"[.!?]?$");
    static final String SIZE_HELP="Podaj szerokość × głębokość × wysokość z jedną jednostką, np. "
        +"„Zrób model 3D stołu 120 × 70 × 75 cm”. Obsługuję 0,12–12 m, "
        +"0,12–5 m i 0,15–8 m. Wybierz jeden prosty rekwizyt.";

    static boolean needsSizeHelp(String text) {
        return ChatProtocol.has(ChatProtocol.folded(text),
            "[0-9]\\s*(?:mm|cm|m)?\\s*[x×]\\s*[0-9]|\\bwymiar(?:y|ach)\\b");
    }

    static String normalized(String text) {
        String value=CreativeIntent.LOCAL_ONLY.matcher(ChatProtocol.folded(text)).replaceAll(" ").trim();
        return CreativeRequest066.candidate(value.replaceAll("^[ ,;]+|[\\s,;]+[.!?]?$","").replaceFirst("^i\\s+",""));
    }

    static String nounKind(String word){for(int i=0;i<NOUN.length;i++)if(word.matches(NOUN[i]))return KINDS[i];return null;}
    static String sizeSuffix(String body){Matcher m=SIZE.matcher(body);if(!m.find())return "";return dimensions(m)==null?null:body.substring(m.start());}
    static String sizeNote(String text) {
        Matcher match=SIZE.matcher(normalized(text));
        if(!match.find())return "o standardowych wymiarach";
        String labels=(match.group(1)+" × "+match.group(2)+" × "+match.group(3)).replace('.',',');
        return "o wymiarach "+labels+" "+match.group(4)+" (szerokość × głębokość × wysokość)";
    }

    private static double metres(String amount,String unit) {
        double divisor=unit.equals("mm")?1000:unit.equals("cm")?100:1;
        return Double.parseDouble(amount.replace(',','.'))/divisor;
    }

    private static double[] checkedSize(double[] size) {
        if(size[0]<.12||size[0]>12||size[1]<.12||size[1]>5||size[2]<.15||size[2]>8)return null;
        return size;
    }

    private static double[] dimensions(Matcher match) {
        double[] size=new double[3];
        for(int i=0;i<3;i++)size[i]=metres(match.group(i+1),match.group(4));
        return checkedSize(size);
    }

    static double[] resized(double[] current,int axis,String text) {
        if(axis==3) {
            Matcher match=Pattern.compile(TRIPLE).matcher(text);
            return match.matches()?dimensions(match):null;
        }
        Matcher match=SINGLE.matcher(text);
        if(!match.matches())return null;
        double[] size=current.clone();
        size[axis]=metres(match.group(1),match.group(2));
        return checkedSize(size);
    }

    static JSONArray namedColor(String word) {
        for(int i=0;i<COLORS.length;i++)if(word.matches(COLORS[i]))return CreativeTemplates.vec(RGB[i]);
        return null;
    }

    static JSONObject parse(String text)throws Exception {
        if(text==null||text.length()>220||!"model3d".equals(CreativeIntent.explicit(text)))return null;
        String t=normalized(text);
        Matcher match=SIZE.matcher(t);
        boolean sized=match.find();
        if(sized)t=t.substring(0,match.start());
        t=t.replaceAll("[,.?!]+"," ").trim();
        Set<Integer> kind=new LinkedHashSet<>(),mat=new LinkedHashSet<>(),color=new LinkedHashSet<>();
        for(String word:t.split("\\s+")){
            boolean known=word.matches(OTHER);
            for(int i=0;i<NOUN.length;i++)if(word.matches(NOUN[i])){kind.add(i);known=true;}
            for(int i=0;i<MAT.length;i++)if(word.matches(MAT[i])){mat.add(i);known=true;}
            for(int i=0;i<COLORS.length;i++)if(word.matches(COLORS[i])){color.add(i);known=true;}
            if(!known)return null;
        }
        if(kind.size()!=1||mat.size()>1||color.size()>1)return null;
        int k=kind.iterator().next();String surface=mat.isEmpty()?(k==4?"stone":k==5||k==6?"metal":"wood"):SURF[mat.iterator().next()];
        double[] rgb=color.isEmpty()?(surface.equals("wood")?RGB[5]:RGB[6]):RGB[color.iterator().next()];
        double[] sz=sized?dimensions(match):SIZES[k];
        if(sz==null)return null;
        JSONObject spec=new JSONObject().put("kind",KINDS[k]).put("width",sz[0]).put("depth",sz[1]).put("height",sz[2]).put("primary_color",CreativeTemplates.vec(rgb)).put("secondary_color",CreativeTemplates.vec(.18,.19,.20)).put("surface",surface);
        return CreativeTemplates.expand(spec);
    }
}
