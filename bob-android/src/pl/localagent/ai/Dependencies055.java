package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Read-only dependency declarations; never installs, executes or requests URLs. */
final class Dependencies055 {
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:zależności|zaleznosci)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{0,130}(?:requirements\\.txt|package\\.json))[?!]?").matcher(text.trim());
  if(!m.matches())return null;String p=m.group(1),base=p.substring(p.lastIndexOf('/')+1);return Arrays.asList("requirements.txt","package.json").contains(base)?p:null;
 }
 static final Pattern PY_SPEC=Pattern.compile("([A-Za-z0-9][A-Za-z0-9._-]{0,79})(?:\\[[A-Za-z0-9_,.-]{1,60}\\])?\\s*((?:==|~=|>=|<=|!=|>|<)\\s*[A-Za-z0-9][A-Za-z0-9.*+!-]{0,79})?");
 static final Pattern NPM_NAME=Pattern.compile("(?:@[a-z0-9][a-z0-9._-]{0,39}/)?[a-z0-9][a-z0-9._-]{0,79}");
 static final Pattern NPM_VERSION=Pattern.compile("[0-9a-zA-Z.*+~^<>=| -]{1,80}");
 static final Pattern SEMVER=Pattern.compile("[0-9]+\\.[0-9]+\\.[0-9]+(?:-[A-Za-z0-9.-]+)?(?:\\+[A-Za-z0-9.-]+)?");
 static boolean visible(String name){return !Pattern.compile("(?i)secret|credential|password|token|private.key").matcher(name).find()&&ProjectReadPolicy.scrub(name).equals(name);}
 static String reqReport(String source){
  if(source.startsWith("\ufeff"))source=source.substring(1);
  List<String> rows=new ArrayList<>();Set<String> seen=new HashSet<>();int pinned=0,ranges=0,bare=0,unknown=0,duplicates=0;
  for(String raw:source.split("\\r\\n|\\r|\\n",-1)){
   String line=raw.trim();if(line.isEmpty()||line.startsWith("#"))continue;
   Matcher m=PY_SPEC.matcher(line);if(!m.matches()||!visible(m.group(1))){unknown++;continue;}
   String name=m.group(1),norm=name.toLowerCase(Locale.ROOT).replaceAll("[-_.]+","-"),spec=m.group(2)==null?"":m.group(2).replace(" ","");
   if(!seen.add(norm)){duplicates++;continue;}if(spec.startsWith("==")&&!spec.contains("*"))pinned++;else if(!spec.isEmpty())ranges++;else bare++;
   if(rows.size()<12)rows.add("• "+name+(spec.isEmpty()?" (bez wersji)":spec));
  }
  return "requirements.txt: unikalne rozpoznane zależności "+seen.size()+"; dokładne wersje "+pinned+"; zakresy "+ranges+"; bez wersji "+bare+"; powtórzenia "+duplicates+"; nierozpoznane "+unknown+"."+(rows.isEmpty()?"":"\n"+String.join("\n",rows))+(seen.size()>12?"\nLista skrócona do 12.":"")+"\nNie instalowałem pakietów, nie sprawdzałem dostępności ani rzeczywistych importów. Adresy, opcje i złożone deklaracje pominięto.";
 }
 static String npmReport(String source)throws Exception{
  if(source.startsWith("\ufeff"))source=source.substring(1);JsonFormat052.validate(source);JSONObject doc=new JSONObject(source);
  List<String> rows=new ArrayList<>();Set<String> seen=new HashSet<>();int pinned=0,ranges=0,unknown=0,duplicates=0;
  for(String section:new String[]{"dependencies","devDependencies","optionalDependencies","peerDependencies"}){
   if(!doc.has(section))continue;JSONObject values=doc.optJSONObject(section);if(values==null){unknown++;continue;}
   List<String> names=new ArrayList<>();Iterator<String> it=values.keys();while(it.hasNext())names.add(it.next());Collections.sort(names);
   for(String name:names){Object raw=values.opt(name);if(!NPM_NAME.matcher(name).matches()||!visible(name)||!(raw instanceof String)){unknown++;continue;}
    String version=(String)raw;if(!NPM_VERSION.matcher(version).matches()||version.trim().isEmpty()||!(SEMVER.matcher(version).matches()||version.matches("[0-9.*~^<>=| +\\-]+|(?:latest|next)"))){unknown++;continue;}
    if(!seen.add(name)){duplicates++;continue;}if(SEMVER.matcher(version).matches())pinned++;else ranges++;
    if(rows.size()<12)rows.add("• "+name+" "+version+" ("+section+")");
   }
  }
  JSONObject scripts=doc.optJSONObject("scripts");
  return "package.json: unikalne rozpoznane zależności "+seen.size()+"; dokładne wersje "+pinned+"; zakresy lub tagi "+ranges+"; powtórzenia między sekcjami "+duplicates+"; nierozpoznane "+unknown+"; deklaracje skryptów "+(scripts==null?0:scripts.length())+"."+(rows.isEmpty()?"":"\n"+String.join("\n",rows))+(seen.size()>12?"\nLista skrócona do 12.":"")+"\nNie wykonywałem skryptów ani instalacji; adresy i złożone deklaracje pominięto. Nie sprawdzałem rejestru pakietów.";
 }
}
