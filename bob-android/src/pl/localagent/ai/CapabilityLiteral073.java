package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Only a unique adjacent swap of an explicit format literal inside a complete typed grammar. */
final class CapabilityLiteral073 {
 static final Set<String> FORMATS=Collections.unmodifiableSet(new HashSet<>(Arrays.asList("docx doc docm dot dotx dotm odt ott rtf txt pdf xps oxps epub html htm xml json csv tsv xls xlsx xlsm xltx ppt pptx pptm potx odp ods pages numbers key zip 7z gz tar".split(" "))));
 static final Pattern TOKEN=Pattern.compile("(?<!\\S)\\.?[a-z0-9]{3,8}(?!\\S)");
 static String transposed(String word,Set<String> vocabulary){
  if(vocabulary.contains(word))return null;
  Set<String> hits=new HashSet<>();
  for(int i=0;i<word.length()-1;i++)if(word.charAt(i)!=word.charAt(i+1)){
   String other=word.substring(0,i)+word.charAt(i+1)+word.charAt(i)+word.substring(i+2);
   if(vocabulary.contains(other))hits.add(other);
  }
  return hits.size()==1?hits.iterator().next():null;
 }
 static boolean exact(String body,Pattern[] rules){for(Pattern p:rules)if(p.matcher(body).matches())return true;return false;}
 static String resolve(String body,Pattern[] rules,Set<String> allowed,Set<String> vocabulary){
  if(body==null||body.length()>400||exact(body,rules))return body;
  Set<String> hits=new HashSet<>();Matcher m=TOKEN.matcher(body);
  while(m.find()){
   String raw=m.group();boolean dot=raw.startsWith(".");String word=dot?raw.substring(1):raw;
   String hit=transposed(word,vocabulary);if(hit==null||!allowed.contains(hit))continue;
   String normalized=body.substring(0,m.start())+(dot?".":"")+hit+body.substring(m.end());
   if(exact(normalized,rules))hits.add(normalized);
  }
  return hits.size()==1?hits.iterator().next():body;
 }
}
