package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class GodotAndroidExport061 {
 static final String BAD="Nie potwierdziłem konfiguracji eksportu. Wybierz folder Godot z jednoznacznym export_presets.cfg.";
 static final String[] ARCH={"arm64-v8a","armeabi-v7a","x86_64","x86"};
 static final Set<String> TOP=new HashSet<>(Arrays.asList("platform","export_filter","runnable"));
 static final Set<String> OPTS=new HashSet<>(Arrays.asList("gradle_build/use_gradle_build","package/unique_name","version/code","version/name","permissions/internet","architectures/arm64-v8a","architectures/armeabi-v7a","architectures/x86_64","architectures/x86"));
 static boolean request(String t){return Arrays.asList("sprawdz eksport android w godot","sprawdz konfiguracje eksportu android godot","sprawdz gotowosc eksportu android godot","sprawdz ustawienia apk godot").contains(NaturalChat.fold(t).trim().replaceAll("\\s+"," ").replaceFirst("[ .!?]+$",""));}
 static IOException bad(){return new IOException(BAD);}
 static String bool(String v){return "true".equals(v)?"tak":"false".equals(v)?"nie":"niepotwierdzone";}
 static Map<String,Map<String,String>> parse(String body)throws IOException{
  if(body.getBytes(java.nio.charset.StandardCharsets.UTF_8).length>80000||body.indexOf(0)>=0)throw bad();
  Map<String,Map<String,String>> data=new HashMap<>();String current=null;ArrayDeque<Character> stack=new ArrayDeque<>();
  for(String raw:body.replaceFirst("^\\uFEFF","").split("\\R",-1)){
   if(raw.length()>16000)throw bad();boolean more=!stack.isEmpty(),q=false,escape=false;
   for(int i=0;i<raw.length();i++){char c=raw.charAt(i);if(q){if(escape)escape=false;else if(c=='\\')escape=true;else if(c=='"')q=false;}else if(c=='"')q=true;else if(c==';'){raw=raw.substring(0,i);break;}else if("([{".indexOf(c)>=0){stack.push(c);if(stack.size()>64)throw bad();}else if(")]}".indexOf(c)>=0){if(stack.isEmpty()||stack.pop()!="([{".charAt(")]}".indexOf(c)))throw bad();}}
   if(q)throw bad();String line=raw.trim();if(more||line.isEmpty())continue;
   if(line.startsWith("[")){Matcher m=Pattern.compile("\\[preset\\.(0|[1-9][0-9]?)(\\.options)?\\]").matcher(line);if(!m.matches()||!stack.isEmpty())throw bad();current=m.group(1)+(m.group(2)==null?"":".options");if(data.containsKey(current))throw bad();data.put(current,new HashMap<>());continue;}
   int eq=line.indexOf('=');if(current==null||eq<0)throw bad();String key=line.substring(0,eq).trim(),value=line.substring(eq+1).trim();if(!key.matches("[A-Za-z0-9_./-]{1,160}"))throw bad();
   if(!(current.endsWith(".options")?OPTS:TOP).contains(key))continue;Map<String,String> rows=data.get(current);if(rows.containsKey(key)||!stack.isEmpty())throw bad();rows.put(key,value);
  }
  if(!stack.isEmpty())throw bad();for(String key:data.keySet())if(key.endsWith(".options")&&!data.containsKey(key.substring(0,key.length()-8)))throw bad();return data;
 }
 static String report(String body)throws IOException{
  Map<String,Map<String,String>> data=parse(body);List<Integer> ids=new ArrayList<>();for(String k:data.keySet())if(!k.endsWith(".options")&&"\"Android\"".equals(data.get(k).get("platform")))ids.add(Integer.parseInt(k));Collections.sort(ids);StringBuilder out=new StringBuilder("Presety eksportu Android Godot: "+ids.size()+".");
  for(int i:ids.subList(0,Math.min(ids.size(),10))){Map<String,String> top=data.get(""+i),o=data.getOrDefault(i+".options",Collections.emptyMap());String[] f=new String[4];for(int j=0;j<4;j++)f[j]=bool(o.get("architectures/"+ARCH[j]));out.append("\nPreset "+i+": ARM64 "+f[0]+", ARMv7 "+f[1]+", x86_64 "+f[2]+", x86 "+f[3]+".");if(f[0].equals("nie"))out.append("\n• ARM64 jest jawnie wyłączone: sprawdź to dla nowoczesnego telefonu ARM64.");if(Arrays.stream(f).allMatch("nie"::equals))out.append("\n• Wszystkie cztery architektury jawnie wyłączone.");
  String pkg=o.getOrDefault("package/unique_name",""),code=o.getOrDefault("version/code","");pkg=pkg.matches("\"[A-Za-z][A-Za-z0-9_]*(?:\\.[A-Za-z][A-Za-z0-9_]*){1,15}\"")?pkg.substring(1,pkg.length()-1):"niepotwierdzony";if(!code.matches("[1-9][0-9]{0,9}"))code="niepotwierdzony";out.append("\nPakiet: "+pkg+"; kod wersji: "+code+"; Gradle: "+bool(o.get("gradle_build/use_gradle_build"))+"; INTERNET: "+bool(o.get("permissions/internet"))+".");String filter=top.get("export_filter");out.append("\nFiltr zasobów: "+(Arrays.asList("\"all_resources\"","\"scenes\"","\"resources\"","\"exclude\"","\"customized\"").contains(filter)?filter.substring(1,filter.length()-1):"niepotwierdzony")+".");}
  if(ids.size()>10)out.append("\nPokazuję pierwszych 10 presetów.");return out.append("\nTylko jawne deklaracje export_presets.cfg. Nie analizuję ani nie wyświetlam wartości pól podpisywania, nie uruchamiam Godota, eksportu, Gradle ani APK; nie potwierdzam zgodności urządzenia.").toString();
 }
}
