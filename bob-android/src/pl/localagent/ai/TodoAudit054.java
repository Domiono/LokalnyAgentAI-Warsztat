package pl.localagent.ai;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import java.text.Normalizer;
/** Conservative source comment TODO/FIXME inventory, never raw comment text. */
final class TodoAudit054 {
 static boolean requested(String text){
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT),Normalizer.Form.NFD).replaceAll("\\p{M}","").replace('ł','l').trim().replaceAll("(?<![ ?!.])[ ?!.]+$","");
  return t.matches("(?:pokaz|znajdz|sprawdz|wypisz) (?:mi )?(?:todo(?: i fixme)?|fixme|zadania do zrobienia|znaczniki todo(?: i fixme)?) w projekcie");
 }
 static final Pattern MARKER=Pattern.compile("^\\s*#*\\s*(TODO|FIXME)\\b",Pattern.CASE_INSENSITIVE);
 static final Pattern FSTRING=Pattern.compile("(?i)(?<![\\w])(?:fr|rf|f)$");
 static final class Hit {int n;String kind;Hit(int n,String kind){this.n=n;this.kind=kind;}}
 static final class Hits {List<Hit> rows=new ArrayList<>();boolean partial;}
 static Hits markers(String source){
  Hits h=new Hits();String state="";String[] lines=source.split("\\r\\n|\\r|\\n",-1);
  for(int n=0;n<lines.length;n++){
   if(n>=5000){h.partial=true;return h;}String line=lines[n];
   for(int i=0;i<line.length();){
    char c=line.charAt(i);
    if(!state.isEmpty()){
     if(c=='\\'){i+=2;continue;}
     if(line.startsWith(state,i)){i+=state.length();state="";continue;}i++;continue;
    }
    if(c=='#'){Matcher m=MARKER.matcher(line.substring(i+1));if(m.find())h.rows.add(new Hit(n+1,m.group(1).toUpperCase(Locale.ROOT)));break;}
    if(c=='"'||c=='\''){
     if(FSTRING.matcher(line.substring(0,i)).find()){h.partial=true;return h;}
     String one=String.valueOf(c),three=one+one+one;state=line.startsWith(three,i)?three:one;i+=state.length();continue;
    }i++;
   }
   if(state.length()==1){h.partial=true;if(!line.endsWith("\\"))return h;}
  }h.partial|=!state.isEmpty();return h;
 }
 static String run(ProjectAudit052.Reader reader,List<String> files,boolean limited){
  int eligible=0,scanned=0,failed=0,total=0,todo=0,fixme=0;List<String> rows=new ArrayList<>();
  for(String p:files){String lower=p.toLowerCase(Locale.ROOT);if(!lower.endsWith(".py")&&!lower.endsWith(".gd"))continue;
   if(eligible++>=ProjectAudit052.LIMIT){limited=true;break;}
   try{
    byte[] data=ProjectAudit052.read(reader,p);if(total+data.length>ProjectAudit052.MAX_TOTAL){limited=true;break;}total+=data.length;
    String source=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(data)).toString();if(source.startsWith("\ufeff"))source=source.substring(1);scanned++;
    if(source.contains("-----BEGIN ")&&source.contains("PRIVATE KEY-----")){limited=true;continue;}
    Hits h=markers(source);limited|=h.partial;
    for(Hit hit:h.rows){if(hit.kind.equals("TODO"))todo++;else fixme++;if(rows.size()<15)rows.add("• "+hit.kind+" — "+ProjectAudit052.label(p)+":"+hit.n);}
   }catch(Exception e){failed++;}
  }
  String answer="Znaczniki w komentarzach: TODO "+todo+", FIXME "+fixme+". Sprawdzono "+scanned+" plików Python/GDScript; niedostępne: "+failed+".";
  if(!rows.isEmpty())answer+="\n"+String.join("\n",rows);
  if(limited||failed>0||todo+fixme>15)answer+="\nWynik ograniczony; nie wszystkie znaczniki musiały zostać wykryte lub pokazane.";
  return answer+"\nTo notatki autorów, nie potwierdzone błędy. Bez ujawniania treści komentarzy, uruchamiania kodu ani zmian.";
 }
}
