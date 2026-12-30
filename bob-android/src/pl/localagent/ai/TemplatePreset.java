package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Narrow, deterministic preset requests. No LLM-generated tool instructions or code. */
final class TemplatePreset {
    private static final String[] KINDS={"bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet"};
    private static final String[] NOUN={"lawk(?:a|e|i|o|ami)?","stol(?:ek|ka|ki|ku)","stol(?:u|em|y|ow)?","skrzyni(?:a|e|i)?","donic(?:a|e|y|zka|zke|zki)","slup(?:ek|ka|ki|ku)","latarni(?:a|e|i)?","ogrodzeni(?:e|a|u)","szafk(?:a|e|i)"};
    private static final double[][] SIZES={{1.5,.52,.86},{.38,.38,.45},{1.2,.7,.75},{.6,.4,.35},{.45,.45,.5},{.18,.18,.9},{1.2,.4,3.8},{1.8,.12,1.1},{.8,.4,.85}};
    private static final String[] MAT={"drewn(?:o|a|ian\\w*)","metal(?:u|owy|owa|owej|owe|owego|owa\\w*)?","kamien(?:ia|ny|na|nej|ne|nego)?","tkanin(?:a|y|e)"};
    private static final String[] SURF={"wood","metal","stone","fabric"};
    private static final String[] COLORS={"czerwon\\w*","niebiesk\\w*","zielon\\w*","czarn\\w*","bial\\w*","brazow\\w*","szar\\w*"};
    private static final double[][] RGB={{.55,.055,.04},{.055,.15,.55},{.06,.40,.16},{.035,.035,.035},{.88,.88,.84},{.31,.16,.07},{.37,.38,.39}};
    private static final String OTHER="(?:to|a|no|ok|dobrze|prosze|teraz|czy|mozesz|moglbys|moglabys|mi|chce|abys|zeby|bys|zrob(?:ic|isz|il|ila)?|stworz(?:yc|ysz|yl|yla)?|wygeneruj(?:esz)?|wygenerowac|przygotuj|przygotowac|utworz|zbuduj|generuj|model(?:u)?|3d|rekwizyt(?:u)?|prosty|prosta|proste|prostego|prostej|parkow\\w*|kolor(?:ze|u)?|z|drewna|metalu|kamienia)";
    static JSONObject parse(String text)throws Exception {
        if(text==null||text.length()>220||!"model3d".equals(CreativeIntent.explicit(text)))return null;
        String t=ChatProtocol.folded(text).trim().replaceAll("[,.?!]+"," ").trim();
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
        double[] sz=SIZES[k];
        JSONObject spec=new JSONObject().put("kind",KINDS[k]).put("width",sz[0]).put("depth",sz[1]).put("height",sz[2]).put("primary_color",CreativeTemplates.vec(rgb)).put("secondary_color",CreativeTemplates.vec(.18,.19,.20)).put("surface",surface);
        return CreativeTemplates.expand(spec);
    }
}
