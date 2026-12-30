package pl.localagent.ai;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact declaration candidates from bounded project text; no execution. */
final class SymbolFind054 {
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)(?:gdzie\\s+jest|znajdź|znajdz|pokaż|pokaz)\\s+(?:definicj(?:a|ę|e)\\s+)?(?:funkcj(?:a|ę|e)|metod(?:a|ę|e))\\s+([A-Za-z_][A-Za-z0-9_]{0,79})(?:\\s+w\\s+projekcie)?[?!]?").matcher(text.trim());
  return m.matches()?m.group(1):null;
 }
 static final class Hits {List<Integer> lines=new ArrayList<>();boolean partial;}
 static Hits declarations(String source,String name,boolean python){
  Pattern p=Pattern.compile(python?"^\\s*(?:async\\s+)?def\\s+([A-Za-z_]\\w*)\\s*\\(":"^\\s*(?:static\\s+)?func\\s+([A-Za-z_]\\w*)\\s*\\(");
  String state="";Hits h=new Hits();String[] lines=source.split("\\r\\n|\\r|\\n",-1);
  for(int n=0;n<lines.length;n++){
   if(n>=5000){h.partial=true;break;}
   String line=lines[n];if(state.isEmpty()){Matcher m=p.matcher(line);if(m.find()&&m.group(1).equals(name))h.lines.add(n+1);}
   for(int i=0;i<line.length();){
    char c=line.charAt(i);
    if(!state.isEmpty()){
     if(c=='\\'){i+=2;continue;}
     if(line.startsWith(state,i)){i+=state.length();state="";continue;}
     i++;continue;
    }
    if(c=='#')break;
    if(c=='"'||c=='\''){String one=String.valueOf(c);String three=one+one+one;state=line.startsWith(three,i)?three:one;i+=state.length();continue;}
    i++;
   }
   if(state.length()==1)h.partial=true;
  }
  h.partial|=!state.isEmpty();return h;
 }
 static String run(ProjectAudit052.Reader reader,List<String> files,boolean limited,String name){return run(reader,files,limited,name,null);}
 static String run(ProjectAudit052.Reader reader,List<String> files,boolean limited,String name,JSONArray details){
  int eligible=0,scanned=0,failed=0,total=0,matches=0;
  List<String> rows=new ArrayList<>();
  for(String p:files){
   String lower=p.toLowerCase(Locale.ROOT);if(!lower.endsWith(".py")&&!lower.endsWith(".gd"))continue;
   if(eligible++>=ProjectAudit052.LIMIT){limited=true;break;}
   try{
    byte[] data=ProjectAudit052.read(reader,p);
    if(total+data.length>ProjectAudit052.MAX_TOTAL){limited=true;break;}total+=data.length;
    String source=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(data)).toString();
    if(source.startsWith("\ufeff"))source=source.substring(1);scanned++;
    if(source.contains("-----BEGIN ")&&source.contains("PRIVATE KEY-----")){limited=true;continue;}
    Hits h=declarations(source,name,lower.endsWith(".py"));limited|=h.partial;
    for(int n:h.lines){matches++;if(rows.size()<12){rows.add("• "+matches+". "+ProjectAudit052.label(p)+":"+n);if(details!=null)details.put(new JSONObject().put("path",p).put("line",n).put("sha",ProjectAudit052.hash(data)));}}
   }catch(Exception e){failed++;}
  }
  String answer="Kandydaci deklaracji funkcji "+name+": "+matches+". Sprawdzono "+scanned+" plików Python/GDScript; niedostępne: "+failed+".";
  if(!rows.isEmpty())answer+="\n"+String.join("\n",rows);
  if(limited||failed>0||matches>12)answer+="\nWynik ograniczony; część deklaracji mogła pozostać niewykryta.";
  return answer+"\nOdczyt tekstowy, bez uruchamiania kodu i bez zmian.";
 }
}
