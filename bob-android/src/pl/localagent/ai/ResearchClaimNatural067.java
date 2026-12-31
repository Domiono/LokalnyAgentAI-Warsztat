package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Natural public named-subject capability question, no implicit private context. */
final class ResearchClaimNatural067{
 static final Pattern PUBLIC=Pattern.compile("^(?:silnik|program|pakiet|system|narzedzie|aplikacja|oprogramowanie|urzadzenie|format|platforma|usluga|serwis|biblioteka|firma|instytucja|muzeum|lotnisko|model|produkt)\\s+\\S+");
 static String[] request(String text){
  if(text==null||text.length()>150||!PublicWeb.domains(text).isEmpty())return null;
  Matcher m=Pattern.compile("(?iu)czy\\s+(.+)[?]").matcher(text.trim());if(!m.matches())return null;
  String[] spec=ResearchClaim065.request("Sprawdź w internecie, czy "+m.group(1).trim());if(spec==null||spec.length!=2)return null;
  String[] words=ResearchPolicy.fold(spec[0]).split(" ");int idx=Integer.parseInt(spec[1]);
  if(!PUBLIC.matcher(String.join(" ",Arrays.copyOfRange(words,0,idx))).find()||!Arrays.asList("obsluguje","wspiera","dopuszcza","oferuje").contains(words[idx]))return null;
  if(!Collections.disjoint(Arrays.asList(words),Arrays.asList("ten","ta","to","tego","tam","tutaj","on","ona","jego","jej","ich","tenze","siebie","nam","mnie")))return null;
  return spec;
 }
}
