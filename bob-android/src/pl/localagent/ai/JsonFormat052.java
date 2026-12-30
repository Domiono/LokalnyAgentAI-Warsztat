package pl.localagent.ai;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.regex.*;
/** Strict, lossless token-preserving JSON formatting; no inference. */
final class JsonFormat052{
 static final class Request{final String path;final boolean compact;Request(String p,boolean c){path=p;compact=c;}}
 static Request request(String text){
  Matcher m=Pattern.compile("(?iu)(?:sformatuj|uporządkuj|uporzadkuj|skompaktuj|minifikuj)\\s+(?:json\\s+|plik\\s+)?([A-Za-z0-9_./-]{1,160}\\.json)[?!]?").matcher(text.trim());
  String t=text.trim().toLowerCase(Locale.ROOT);return m.matches()?new Request(m.group(1),t.startsWith("skompaktuj")||t.startsWith("minifikuj")):null;
 }
 static void validate(String text)throws IOException{
  if(text.getBytes(StandardCharsets.UTF_8).length>80000)throw new IOException("JSON przekracza limit rozmiaru.");
  StaticCheck051.Json j=new StaticCheck051.Json(text);j.countDuplicates=true;j.parse();if(j.duplicates!=0)throw new IOException("JSON ma powtórzone klucze; nie zmieniam.");
 }
 static String compact(String text){
  StringBuilder out=new StringBuilder();boolean inside=false,escape=false;
  for(int i=0;i<text.length();i++){char c=text.charAt(i);
   if(inside){out.append(c);if(escape)escape=false;else if(c=='\\')escape=true;else if(c=='"')inside=false;}
   else if(c=='"'){inside=true;out.append(c);}else if(" \t\r\n".indexOf(c)<0)out.append(c);
  }return out.toString();
 }
 static void newline(StringBuilder out,int depth){out.append('\n');for(int i=0;i<depth;i++)out.append("  ");}
 static String format(String source,boolean minify)throws IOException{
  validate(source);String raw=compact(source);StringBuilder out=new StringBuilder();boolean inside=false,escape=false;int depth=0;
  for(int i=0;i<raw.length();i++){char c=raw.charAt(i);
   if(inside){out.append(c);if(escape)escape=false;else if(c=='\\')escape=true;else if(c=='"')inside=false;continue;}
   if(c=='"'){inside=true;out.append(c);}
   else if(c=='{'||c=='['){out.append(c);if(++depth>64)throw new IOException("Zbyt głęboka struktura JSON.");if(i+1<raw.length()&&"}]".indexOf(raw.charAt(i+1))<0)newline(out,depth);}
   else if(c=='}'||c==']'){--depth;if(i>0&&"{[".indexOf(raw.charAt(i-1))<0)newline(out,depth);out.append(c);}
   else if(c==','){out.append(c);newline(out,depth);}else if(c==':')out.append(": ");else out.append(c);
   if(out.length()>80000&&!minify)throw new IOException("Wynik za duży.");
  }
  String result=(minify?raw:out.toString())+"\n";if(!compact(result).equals(raw))throw new IOException("Nie potwierdzono zachowania treści.");validate(result);return result;
 }
}
