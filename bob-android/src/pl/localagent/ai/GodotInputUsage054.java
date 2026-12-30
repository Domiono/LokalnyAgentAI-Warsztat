package pl.localagent.ai;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
/** Model-free explicit input usage cross-check against project.godot. */
final class GodotInputUsage054{
 static final Pattern CALL=Pattern.compile("(?<![A-Za-z0-9_.])Input\\s*\\.\\s*(?:is_action_pressed|is_action_just_pressed|is_action_just_released|get_action_strength|get_action_raw_strength)\\s*\\(\\s*&?(\"|')([A-Za-z_][A-Za-z0-9_.-]{0,79})\\1\\s*[,)]");
 static boolean requested(String text){return Arrays.asList("sprawdz brakujace akcje sterowania godot","sprawdz akcje input w skryptach godot","porownaj akcje sterowania ze skryptami godot").contains(NaturalChat.fold(text).replaceFirst("(?<![ ?!.])[ ?!.]+$",""));}
 static final class Hit{int line;String action;Hit(int l,String a){line=l;action=a;}}
 static final class Hits{List<Hit> rows=new ArrayList<>();boolean partial;}
 static Hits usages(String body){
  Hits h=new Hits();String state="";String[] lines=body.split("\\r\\n|\\r|\\n",-1);
  for(int n=0;n<lines.length;n++){
   if(n>=5000){h.partial=true;return h;}String line=lines[n];Matcher m=CALL.matcher(line);
   for(int i=0;i<line.length();){
    char c=line.charAt(i);
    if(!state.isEmpty()){if(c=='\\'){i+=2;continue;}if(line.startsWith(state,i)){i+=state.length();state="";continue;}i++;continue;}
    if(c=='#')break;
    // Keep preceding-character negative lookbehind valid when creating region.
    m.region(i,line.length()).useTransparentBounds(true);
    if(m.lookingAt()){h.rows.add(new Hit(n+1,m.group(2)));i=m.end();continue;}
    if(c=='"'||c=='\''){String one=String.valueOf(c),three=one+one+one;state=line.startsWith(three,i)?three:one;i+=state.length();continue;}
    i++;
   }
   if(state.length()==1&&!line.endsWith("\\")){h.partial=true;return h;}
  }h.partial=!state.isEmpty();return h;
 }
 static String run(String config,ProjectAudit052.Reader reader,List<String> files,boolean partial){
  GodotInput054.Parsed parsed=GodotInput054.parse(config);partial|=parsed.partial;
  Set<String> declared=new HashSet<>();for(GodotInput054.Entry e:parsed.entries)declared.add(e.name);
  int found=0,missing=0,builtin=0,scanned=0,failed=0,total=0,eligible=0;List<String> rows=new ArrayList<>();
  for(String p:files){if(!p.toLowerCase(Locale.ROOT).endsWith(".gd"))continue;if(eligible++>=ProjectAudit052.LIMIT){partial=true;break;}
   try{byte[] raw=ProjectAudit052.read(reader,p);if(total+raw.length>ProjectAudit052.MAX_TOTAL){partial=true;break;}total+=raw.length;
    String body=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();if(body.startsWith("\ufeff"))body=body.substring(1);scanned++;
    if(body.contains("-----BEGIN ")&&body.contains("PRIVATE KEY-----")){partial=true;continue;}
    Hits h=usages(body);partial|=h.partial;
    for(Hit hit:h.rows){found++;if(declared.contains(hit.action))continue;if(hit.action.startsWith("ui_")){builtin++;continue;}missing++;
     if(rows.size()<15){String name=hit.action.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*")?"[nazwa ukryta]":hit.action;rows.add("• "+ProjectAudit052.label(p)+":"+hit.line+" — "+name);}}
   }catch(Exception e){failed++;}
  }
  String b="Jawne wywołania Input w GDScript: "+found+"; bez rozpoznanej deklaracji w project.godot: "+missing+"; akcje ui_ pominięte: "+builtin+". Sprawdzono "+scanned+" skryptów; niedostępne: "+failed+".";
  if(!rows.isEmpty())b+="\n"+String.join("\n",rows);
  if(partial||failed>0||missing>15)b+="\nWynik ograniczony; część deklaracji lub wywołań mogła pozostać niewykryta.";
  return b+"\nTo kandydaci do sprawdzenia, nie potwierdzone błędy: akcje mogą być dodane dynamicznie. Nie uruchomiłem kodu ani nie zmieniłem projektu.";
 }
}
