package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Exact numeric constraints in live research; share existing quantity tokenizer. */
final class ResearchNumbers066{
 static final Pattern DATE=Pattern.compile("(?<![\\w-])\\d{4}-\\d{2}-\\d{2}(?![\\w-])");
 static Set<String> dates(String text){Set<String> out=new HashSet<>();Matcher m=DATE.matcher(text);while(m.find())out.add(m.group());return out;}
 final Set<String> words,days;final List<String> phrases;
 ResearchNumbers066(String query){words=PageEvidence.localWords(query,true);words.removeIf(s->!s.matches("(?s).*\\d.*"));days=dates(query);phrases=ResearchLiteralPhrase069.constraints(query);}
 boolean active(){return !words.isEmpty()||!days.isEmpty()||phrases==null||!phrases.isEmpty();}
 boolean permits(String text){return PageEvidence.localWords(text,false).containsAll(words)&&dates(text).containsAll(days)&&ResearchLiteralPhrase069.permits(text,phrases);}
}
