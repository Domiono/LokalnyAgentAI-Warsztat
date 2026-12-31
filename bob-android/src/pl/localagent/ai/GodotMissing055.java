package pl.localagent.ai;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
/** Bounded external-resource header scan in a user-selected project. */
final class GodotMissing055 {
 static boolean requested(String text){
  String t=NaturalChat.fold(text).replaceAll("(?<![ ?!.])[ ?!.]+$","");
  return Arrays.asList("sprawdz brakujace zasoby scen godot","znajdz brakujace zasoby scen godot","sprawdz brakujace zasoby w scenach godot").contains(t);
 }
 static final Pattern HEADER=Pattern.compile("\\[(?:gd_scene|gd_resource)(?:\\s+[^\\]]*)?\\]");
 static final Pattern RESOURCE=Pattern.compile("\\[ext_resource(?:\\s+[A-Za-z_][A-Za-z0-9_]*\\s*=\\s*\"[^\"\\\\\\r\\n]*\")+\\s*\\]");
 static final Pattern ATTR=Pattern.compile("([A-Za-z_][A-Za-z0-9_]*)\\s*=\\s*\"([^\"\\\\\\r\\n]*)\"");
 static final class Hit{int line;String ref;boolean uid;Hit(int n,String p,boolean u){line=n;ref=p;uid=u;}}
 static final class Scan{List<Hit> hits=new ArrayList<>();boolean partial;}
 static Scan scan(String source){
  Scan out=new Scan();boolean start=false;String[] lines=source.split("\\r\\n|\\r|\\n",-1);
  for(int n=0;n<lines.length;n++){
   if(n>=5000||out.hits.size()>=100){out.partial=true;return out;}
   String line=lines[n].trim();if(line.isEmpty()||line.startsWith(";")||line.startsWith("#"))continue;if(line.length()>2048){out.partial=true;return out;}
   if(!start){if(!HEADER.matcher(line).matches()){out.partial=true;return out;}start=true;continue;}
   if(!line.startsWith("[ext_resource"))break;
   if(!RESOURCE.matcher(line).matches()){out.partial=true;continue;}
   Matcher m=ATTR.matcher(line);Map<String,String> attrs=new HashMap<>();boolean duplicate=false;
   while(m.find()){if(attrs.put(m.group(1),m.group(2))!=null)duplicate=true;}
   if(duplicate||!attrs.containsKey("path")){out.partial=true;continue;}
   out.hits.add(new Hit(n+1,attrs.get("path"),!attrs.getOrDefault("uid","").isEmpty()));
  }
  out.partial|=!start;return out;
 }
 static final String STALE="Stan sprawdzanych ścieżek zasobów zmienił się podczas kontroli. Powtórz audyt scen Godot. Nie potwierdzam poprzedniego wyniku.";
 static int state(ScriptAssets052.Exists exists,String path){
  try{return exists.file(path)?1:0;}catch(Exception e){return -1;}
 }
 static String run(ProjectAudit052.Reader reader,List<String> files,boolean limited,ScriptAssets052.Exists exists){
  int eligible=0,total=0,scanned=0,failed=0,refs=0,missing=0,uid=0,unconfirmed=0;List<String> rows=new ArrayList<>();Map<String,Integer> states=new LinkedHashMap<>();
  for(String p:files){String lower=p.toLowerCase(Locale.ROOT);if(!lower.endsWith(".tscn")&&!lower.endsWith(".tres"))continue;
   if(eligible++>=ProjectAudit052.LIMIT){limited=true;break;}
   try{
    byte[] data=ProjectAudit052.read(reader,p);if(total+data.length>ProjectAudit052.MAX_TOTAL){limited=true;break;}total+=data.length;
    String source=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(data)).toString();if(source.startsWith("\ufeff"))source=source.substring(1);scanned++;
    if(source.contains("-----BEGIN ")&&source.contains("PRIVATE KEY-----")){limited=true;continue;}
    Scan s=scan(source);limited|=s.partial;
    for(Hit h:s.hits){refs++;if(!SceneSummary053.printable(h.ref)){unconfirmed++;continue;}
     // Resolve exact literal once per audit, never beyond this call.
     String ref=h.ref.substring(6);Integer status=states.get(ref);
     if(status==null){status=state(exists,ref);states.put(ref,status);}
     if(status==0){missing++;if(h.uid)uid++;if(rows.size()<15)rows.add("• "+ProjectAudit052.label(p)+":"+h.line+" — "+h.ref+(h.uid?" (ma UID)":""));}
     else if(status<0)unconfirmed++;
    }
   }catch(Exception e){failed++;}
  }
  for(Map.Entry<String,Integer> e:states.entrySet())if(state(exists,e.getKey())!=e.getValue())return STALE;
  String answer="Brakujące ścieżki zasobów scen Godot: "+missing+" (z UID: "+uid+"); sprawdzone odwołania: "+refs+"; niepotwierdzone: "+unconfirmed+". Sprawdzono "+scanned+" plików scen/zasobów; niedostępne: "+failed+".";
  if(!rows.isEmpty())answer+="\n"+String.join("\n",rows);
  if(limited||failed>0||missing>15)answer+="\nWynik ograniczony; nie sprawdzono wszystkich deklaracji.";
  return answer+"\nTo tylko jawne ścieżki nagłówków ext_resource. UID może wskazywać przeniesiony zasób; nie potwierdzam błędu silnika. Niczego nie uruchomiłem ani nie zmieniłem.";
 }
}
