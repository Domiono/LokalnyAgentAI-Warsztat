package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact retained shared-subject clarification; only local existing creative planners. */
final class CreativeChoice066{
 static final String HOLD="Nie potwierdziłem, którego wcześniejszego opisu dotyczy wybór. Podaj jeden efekt i opis ponownie.";
 static final String UNSUPPORTED="Wybrany wariant nie pasuje do dostępnego lokalnego sposobu tworzenia. Wybierz inny rezultat z tej samej prośby albo opisz go osobno.";
 // Android ICU does not support Java's inline (?U) flag. Explicit Unicode word
 // characters preserve Polish morphology and avoid matching inside a word.
 static final String WORD="[\\p{L}\\p{M}\\p{N}\\p{Pc}]";
 static final String LEFT="(?<!"+WORD+")",RIGHT="(?!"+WORD+")";
 static final String HEAD="(?:zdj(?:ę|e)ci(?:e|a|u)|obraz(?:u)?|fotografi(?:ę|e|i|a)|fotk(?:ę|e|a|i)|portret(?:u)?|ilustracj(?:ę|e|i|a)|wizualizacj(?:ę|e|i|a)|render(?:u)?|model(?:u)?\\s+3d|tekstur(?:ę|e|y|a)|materia(?:ł|l)(?:u)?\\s+pbr)";
 static final String MOD="(?:now\\w*|prost\\w*|realistycz\\w*|fotorealistycz\\w*|ładn\\w*|ladn\\w*|kolorow\\w*|szczegółow\\w*|szczegolow\\w*|drewnian\\w*|metalow\\w*|czerwon\\w*|niebiesk\\w*|brązow\\w*|brazow\\w*|czarn\\w*|biał\\w*|bial\\w*|wysokiej jakości|wysokiej jakosci|szybk\\w*)".replace("\\w",WORD);
 static final Pattern PAIR=Pattern.compile("(?iu)"+LEFT+"((?:"+MOD+"\\s+){0,3})("+HEAD+")\\s+(?:i|oraz|lub|albo)\\s+((?:"+MOD+"\\s+){0,3})("+HEAD+")\\s+(.+)");
 static String kind(String h){String t=NaturalChat.fold(h);return t.startsWith("model")?"model3d":t.startsWith("tekstur")||t.startsWith("material")?"material":"image";}
 static String noun(String h){String t=NaturalChat.fold(h),k=kind(h);if(k.equals("model3d"))return "model 3D";if(k.equals("material"))return "teksturę";if(t.startsWith("zdjec")||t.startsWith("fotografi")||t.startsWith("fotk"))return "zdjęcie";if(t.startsWith("portret"))return "portret";if(t.startsWith("ilustracj"))return "ilustrację";if(t.startsWith("wizualizacj"))return "wizualizację";if(t.startsWith("render"))return "render";return "obraz";}
 static String label(String k){return k.equals("model3d")?"model 3D":k.equals("material")?"tekstura PBR":"obraz";}
 static class Pair{String[] kinds,heads;String subject;Pair(String[] k,String[] h,String s){kinds=k;heads=h;subject=s;}}
 static Pair parse(String text){
  if(text==null||text.length()>350||!TextWorkshop065.valid(text)||PhotoChat059.sensitive(text)||CreativeIntent.engineChoice(NaturalChat.fold(text))!=null||!"creative_multi".equals(CreativeIntent.explicit(text)))return null;
  if(Pattern.compile("\\b(?:zdalnie|online|w chmurze|przez githuba?|na githubie)\\b").matcher(NaturalChat.fold(text)).find())return null;
  Matcher m=PAIR.matcher(text);if(!m.find()||Pattern.compile("(?iu)"+LEFT+HEAD+RIGHT).matcher(text.substring(0,m.start())).find())return null;
  String first=kind(m.group(2)),second=kind(m.group(4)),subject=m.group(5).trim();
  if(Pattern.compile("(?iu)"+LEFT+"(?:i|lub|albo|oraz)\\s+(?:"+MOD+"\\s+){0,3}"+HEAD).matcher(subject).find())return null;
  if(first.equals(second)||subject.length()<2||subject.contains(";")||subject.contains("\n")||subject.contains("\r")||Pattern.compile("(?iu)https?://|[/\\\\]|\\.[a-z][a-z0-9]{1,5}\\b").matcher(subject).find()||PoliteRead066.MIXED.matcher(NaturalChat.fold(subject)).find())return null;
  return new Pair(new String[]{first,second},new String[]{(m.group(1)+noun(m.group(2))).trim(),(m.group(3)+noun(m.group(4))).trim()},subject);
 }
 static TextWorkshop065.Result prepare(String text)throws Exception{
  Pair p=parse(text);if(p==null)return null;return new TextWorkshop065.Result("Dwa możliwe rezultaty z tego samego opisu: 1. "+label(p.kinds[0])+", 2. "+label(p.kinds[1])+". Wybierz numer lub nazwę. Przygotuję wyłącznie lokalny opis, szkic lub teksturę; bez wysyłania do GitHuba.",new JSONObject().put("kind","creative_choice066").put("source_sha066",TextWorkshop065.digest(text)).put("choices066",new JSONArray().put(p.kinds[0]).put(p.kinds[1])));
 }
 static String request(String text,JSONObject a){
  if(a==null||!"creative_choice066".equals(a.optString("kind"))||text==null||text.length()>80)return null;
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","").replaceFirst("^(?:wybieram|chce|poprosze|wole|prosze o) ","");
  if(Arrays.asList("1","2").contains(t))return t;
  if(Arrays.asList("obraz","zdjecie","fotografie","fotografia","ilustracje").contains(t))return "image";
  if(Arrays.asList("model","model 3d").contains(t))return "model3d";
  if(Arrays.asList("teksture","tekstura","material pbr","tekstura pbr").contains(t))return "material";
  if(Arrays.asList("oba","obie","obydwa").contains(t))return "both";return null;
 }
 static Pair original(JSONArray history,JSONObject a)throws Exception{
  String want=a.optString("source_sha066");JSONArray types=a.optJSONArray("choices066");if(!want.matches("[a-f0-9]{64}")||types==null||types.length()!=2)return null;
  for(int i=history.length()-1;i>=Math.max(0,history.length()-40);i--){JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset",false))break;if(!"user".equals(row.optString("role")))continue;String text=row.optString("content");if(!want.equals(TextWorkshop065.digest(text)))continue;Pair p=parse(text);if(p!=null&&p.kinds[0].equals(types.optString(0))&&p.kinds[1].equals(types.optString(1)))return p;}
  return null;
 }
 static int choose(Pair p,String choice){if(choice.equals("1")||choice.equals("2"))return Integer.parseInt(choice)-1;for(int i=0;i<2;i++)if(p.kinds[i].equals(choice))return i;return -1;}
 static String command(Pair p,int i){String text="Zrób "+p.heads[i]+" "+p.subject;return CreativeIntent.localOnly(text)?text:text+" lokalnie";}
}
