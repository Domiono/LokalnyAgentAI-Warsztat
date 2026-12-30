package pl.localagent.ai;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
/** Same-line named call candidates; does not execute or resolve code. */
final class CallFind055 {
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)(?:gdzie\\s+(?:wywołuję|wywoluje|wywoływana\\s+jest|wywolywana\\s+jest)|(?:znajdź|znajdz|pokaż|pokaz)\\s+wywołania|(?:znajdź|znajdz|pokaż|pokaz)\\s+wywolania)\\s+(?:funkcji|funkcję|funkcje|metody)\\s+([A-Za-z_][A-Za-z0-9_]{0,79})(?:\\s+w\\s+projekcie)?[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;
 }
 static SymbolFind054.Hits calls(String source,String name){
  Pattern p=Pattern.compile("(?<![\\p{L}\\p{M}\\p{N}\\p{Pc}])"+Pattern.quote(name)+"[ \t]*\\("),decl=Pattern.compile("(?<![\\p{L}\\p{M}\\p{N}\\p{Pc}])(?:def|func|class)[ \t]+$");
  String state="";SymbolFind054.Hits h=new SymbolFind054.Hits();String[] lines=source.split("\\r\\n|\\r|\\n",-1);
  for(int n=0;n<lines.length;n++){
   if(n>=5000){h.partial=true;break;}
   String line=lines[n];char[] masked=line.toCharArray();
   for(int i=0;i<line.length();){
    char c=line.charAt(i);
    if(!state.isEmpty()){
     int step=c=='\\'?2:line.startsWith(state,i)?state.length():1;
     if(c!='\\'&&line.startsWith(state,i))state="";
     Arrays.fill(masked,i,Math.min(i+step,line.length()),'~');i+=step;continue;
    }
    if(c=='#'){Arrays.fill(masked,i,line.length(),' ');break;}
    if(c=='"'||c=='\''){String one=String.valueOf(c);String three=one+one+one;state=line.startsWith(three,i)?three:one;Arrays.fill(masked,i,i+state.length(),'~');i+=state.length();continue;}
    i++;
   }
   if(state.length()==1)h.partial=true;
   String code=new String(masked);Matcher m=p.matcher(code);
   while(m.find()){if(!decl.matcher(code.substring(0,m.start())).find()){h.lines.add(n+1);break;}}
  }
  h.partial|=!state.isEmpty();return h;
 }
 static String run(ProjectAudit052.Reader reader,List<String> files,boolean limited,String name){
  int eligible=0,scanned=0,failed=0,total=0,matches=0;List<String> rows=new ArrayList<>();
  for(String p:files){
   String lower=p.toLowerCase(Locale.ROOT);if(!lower.endsWith(".py")&&!lower.endsWith(".gd"))continue;
   if(eligible++>=ProjectAudit052.LIMIT){limited=true;break;}
   try{
    byte[] data=ProjectAudit052.read(reader,p);
    if(total+data.length>ProjectAudit052.MAX_TOTAL){limited=true;break;}total+=data.length;
    String source=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(data)).toString();if(source.startsWith("\ufeff"))source=source.substring(1);scanned++;
    if(source.contains("-----BEGIN ")&&source.contains("PRIVATE KEY-----")){limited=true;continue;}
    SymbolFind054.Hits h=calls(source,name);limited|=h.partial;
    for(int n:h.lines){matches++;if(rows.size()<12)rows.add("• "+ProjectAudit052.label(p)+":"+n);}
   }catch(Exception e){failed++;}
  }
  String answer="Wiersze z kandydatami wywołań "+name+": "+matches+". Sprawdzono "+scanned+" plików Python/GDScript; niedostępne: "+failed+".";
  if(!rows.isEmpty())answer+="\n"+String.join("\n",rows);
  if(limited||failed>0||matches>12)answer+="\nWynik ograniczony; nie wszystkie pliki lub wiersze zostały zweryfikowane.";
  return answer+"\nTo dopasowania tekstowe nazwy i nawiasu w tym samym wierszu, nie analiza wykonania ani powiązań funkcji. Pomijam komentarze, literały tekstowe (także interpolacje), deklaracje i wywołania dynamiczne. Bez zmian w projekcie.";
 }
}
