package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class MarkdownLinks056{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+(?:linki|odnośniki|odnosniki)\\s+(?:markdown\\s+)?w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.md)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static final Pattern LINK=Pattern.compile("(?<!\\\\)\\[[^\\[\\]\\\\]{1,200}\\]\\(([^\\s()<>]{1,240})\\)"),FENCE=Pattern.compile("^ {0,3}(`{3,}|~{3,})");
 static String classify(String path,String target,HtmlAssets052.Exists exists){
  if(Pattern.compile("(?i)^(?:https?:)?//").matcher(target).find())return "external";
  if(target.startsWith("#"))return "anchor";
  if(Pattern.compile("^[A-Za-z][A-Za-z0-9+.-]*:").matcher(target).find())return "unknown";
  String name=target.split("[?#]",2)[0];if(name.startsWith("./"))name=name.substring(2);
  if(!name.matches("[A-Za-z0-9_./-]{1,200}")||!name.matches(".*\\.[A-Za-z0-9]{1,12}$"))return "unknown";
  for(String p:name.split("/",-1))if(p.isEmpty()||p.startsWith(".")||p.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*"))return "unknown";
  int at=path.lastIndexOf('/');String dest=(at>=0?path.substring(0,at+1):"")+name;
  try{return exists.file(dest)?"found":"missing";}catch(Exception e){return "unknown";}
 }
 static String report(String source,String path,HtmlAssets052.Exists exists)throws Exception{
  if(source.length()>80000)throw new IllegalArgumentException("limit");
  Map<String,Integer> counts=new LinkedHashMap<>();for(String k:Arrays.asList("found","missing","external","anchor","unknown"))counts.put(k,0);
  ArrayList<String> missing=new ArrayList<>();String fence="";boolean comment=false,limited=false;int n=0,lineNo=0;
  for(String line:source.split("\\r\\n|\\n|\\r",-1)){
   if(++lineNo>5000){limited=true;break;}
   Matcher marker=FENCE.matcher(line);boolean isFence=marker.find();
   if(!fence.isEmpty()){if(isFence&&marker.group(1).charAt(0)==fence.charAt(0)&&marker.group(1).length()>=fence.length()&&line.substring(marker.end()).trim().isEmpty())fence="";continue;}
   if(comment||line.contains("<!--")){comment=!line.contains("-->");continue;}
   if(isFence){fence=marker.group(1);continue;}
   if(line.startsWith("    ")||line.startsWith("\t")||line.contains("`")||line.contains("\\"))continue;
   Matcher m=LINK.matcher(line);
   while(m.find()){
    if(n>=60){limited=true;break;}n++;String k=classify(path,m.group(1),exists);counts.put(k,counts.get(k)+1);
    if(k.equals("missing")&&missing.size()<12)missing.add(Integer.toString(lineNo));
   }
   if(limited)break;
  }
  String out="Jawne linki Markdown: "+n+"; lokalne dostępne "+counts.get("found")+", brak pliku "+counts.get("missing")+", zewnętrzne "+counts.get("external")+", kotwice "+counts.get("anchor")+", niepotwierdzone "+counts.get("unknown")+".";
  if(!missing.isEmpty())out+="\nBrak pliku w wierszach: "+String.join(", ",missing)+".";
  if(limited||counts.get("missing")>missing.size())out+="\nKontrola skrócona.";
  return out+"\nTylko proste odnośniki i obrazy poza blokami kodu; nie sprawdzam kotwic, zewnętrznych stron ani pełnej składni Markdown. Niczego nie pobrałem, nie wysłałem ani nie zmieniłem.";
 }
}
