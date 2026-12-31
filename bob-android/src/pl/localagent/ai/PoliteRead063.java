package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class PoliteRead063{
 static final Pattern PREFIX=Pattern.compile("(?iu)^(?:bob(?:ie)?[, ]+)?(?:(?:czy\\s+)?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys|mógłbyś\\s+mi|moglbys\\s+mi|dasz\\s+radę|dasz\\s+rade)\\s+(?:mi\\s+)?|proszę[, ]+|prosze[, ]+|czy\\s+da\\s+się\\s+|czy\\s+da\\s+sie\\s+)");
 static final String[][] VERBS={{"sprawdzić","sprawdź"},{"sprawdzic","sprawdź"},{"przeanalizować","przeanalizuj"},{"przeanalizowac","przeanalizuj"},{"ocenić","oceń"},{"ocenic","oceń"},{"porównać","porównaj"},{"porownac","porównaj"},{"zestawić","zestaw"},{"zestawic","zestaw"}};
 static String canonical(String text){
  if(text==null||text.length()>350||text.contains("\n")||text.contains("\r"))return text;
  String s=text.trim();Matcher m=PREFIX.matcher(s);if(!m.find())return text;
  String tail=s.substring(m.end());Matcher v=Pattern.compile("(?iu)^([\\wąćęłńóśźż]+)(?=\\s|,|$)").matcher(tail);
  if(!v.find())return text;String verb=v.group(1).toLowerCase(Locale.ROOT);
  for(String[] pair:VERBS)if(verb.equals(pair[0]))return pair[1]+tail.substring(v.end());
  if(Arrays.asList("sprawdź","sprawdz","przeanalizuj","oceń","ocen","porównaj","porownaj","zestaw").contains(verb))return tail;
  return text;
 }
}
