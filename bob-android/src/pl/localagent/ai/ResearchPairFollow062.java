package pl.localagent.ai;
import java.util.regex.*;
import org.json.*;
final class ResearchPairFollow062 {
 static final String HOLD="Najpierw porównaj dwa publiczne tematy. Nie zgaduję ani nie wysyłam prywatnego kontekstu.";
 static boolean valid(JSONObject a){return a!=null&&"research".equals(a.optString("kind"))&&Boolean.TRUE.equals(a.opt("research_pair062"));}
 static String request(String text,JSONObject a){if(!valid(a)||text==null||text.length()>150)return null;String t=ResearchPolicy.fold(text).trim().replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  switch(t){case "a ile to kosztuje":case "a ile kosztuja":return "ceny";case "a jakie sa wymagania sprzetowe":return "wymagan sprzetowych";case "a jaka jest licencja":case "a jakie sa licencje":return "licencji";}
  Matcher m=Pattern.compile("a (?:pod katem|co z) (.{2,65})").matcher(t);if(!m.matches())return null;String f=m.group(1);switch(f){case "cena":return "ceny";case "kosztem":case "koszty":return "kosztow";case "licencja":return "licencji";case "wymaganiami sprzetowymi":return "wymagan sprzetowych";default:return f;}}
 static String[] plan(JSONObject a,String facet){if(!valid(a))return null;JSONArray p=a.optJSONArray("research_pair_topics062");if(p==null||p.length()!=2||!(p.opt(0) instanceof String)||!(p.opt(1) instanceof String))return null;String x=ResearchPair062.safe(p.optString(0)),y=ResearchPair062.safe(p.optString(1)),f=ResearchPair062.safe(facet);if(x==null||y==null||f==null||ResearchPolicy.fold(x).equals(ResearchPolicy.fold(y)))return null;return new String[]{x,y,f};}
}
