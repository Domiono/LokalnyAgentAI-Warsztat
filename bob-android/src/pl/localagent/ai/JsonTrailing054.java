package pl.localagent.ai;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.regex.*;
/** Only remove actual trailing commas, no other tokens or literals changed. */
final class JsonTrailing054 {
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)(?:usuń|usun|napraw)\\s+(?:(?:zbędne|zbedne)\\s+)?(?:końcowe|koncowe)\\s+przecinki\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.json)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;
 }
 static final class Result {final String text;final int count;Result(String t,int c){text=t;count=c;}}
 static String WS=" \t\r\n";
 static Result repair(String source)throws IOException{
  if(source.getBytes(StandardCharsets.UTF_8).length>80000)throw new IOException("JSON przekracza limit.");
  StringBuilder out=new StringBuilder();boolean inside=false,escape=false;char prev=0;int removed=0,depth=0;
  for(int i=0;i<source.length();i++){
   char c=source.charAt(i);
   if(inside){
    out.append(c);
    if(escape)escape=false;else if(c=='\\')escape=true;else if(c=='"'){inside=false;prev=c;}
    continue;
   }
   if(c=='"'){inside=true;out.append(c);continue;}
   if(c=='{'||c=='['){if(++depth>64)throw new IOException("Zbyt głęboka struktura.");}
   else if(c=='}'||c==']')depth--;
   if(c==','){
    int j=i+1;while(j<source.length()&&WS.indexOf(source.charAt(j))>=0)j++;
    if(j<source.length()&&"}]".indexOf(source.charAt(j))>=0&&prev!=0&&"{[,:".indexOf(prev)<0){removed++;prev=c;continue;}
   }
   out.append(c);if(WS.indexOf(c)<0)prev=c;
  }
  String candidate=out.toString();JsonFormat052.validate(candidate);
  if(source.length()-candidate.length()!=removed)throw new IOException("Niepotwierdzona zmiana.");
  return new Result(candidate,removed);
 }
}
