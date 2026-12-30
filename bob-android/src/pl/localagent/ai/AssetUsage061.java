package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.*;
final class AssetUsage061{
 static final String BAD="Nie potwierdziłem odwołań. Wybierz folder Godot i podaj dokładną względną ścieżkę zasobu.";
 static final Pattern PATH=Pattern.compile("(?iu)(?:gdzie\\s+(?:używany|uzywany)\\s+jest|gdzie\\s+(?:używa|uzywa)\\s+się|(?:znajdź|znajdz|pokaż|pokaz)\\s+(?:odwołania|odwolania)\\s+do)\\s+(?:zasobu|zasób|zasob|pliku|plik)\\s+(?:res://)?([A-Za-z0-9_./-]{1,160}\\.(?:gd|tscn|tres|png|jpg|jpeg|webp|glb|gltf|wav|ogg))[?!]?");
 static String request(String text){
  Matcher m=PATH.matcher(text.trim());if(!m.matches())return null;String p=m.group(1);String[] parts=p.split("/",-1);
  if(parts.length>8)return "";
  for(String part:parts){String lower=part.toLowerCase(Locale.ROOT);if(part.isEmpty()||part.startsWith(".")||Arrays.asList("node_modules","venv","__pycache__").contains(lower)||lower.matches(".*(?:secret|credential|password|token|private_key).*"))return "";}
  return p;
 }
 static String run(ProjectAudit052.Reader reader,List<String> files,boolean limited,String path,ScriptAssets052.Exists exists)throws Exception{return run(reader,files,limited,path,exists,null);}
 static final class Details{boolean present,limited;int matches;String file;int line;boolean uid;}
 static String run(ProjectAudit052.Reader reader,List<String> files,boolean limited,String path,ScriptAssets052.Exists exists,Details details)throws Exception{
  if(path.isEmpty())throw new IllegalArgumentException(BAD);
  String target="res://"+path;boolean present=exists.file(path);int total=0,scanned=0,failed=0,matches=0;
  List<String> rows=new ArrayList<>();Collections.sort(files);
  for(int j=0;j<files.size();j++){
   if(j>=ProjectAudit052.LIMIT){limited=true;break;}String file=files.get(j);
   try{
    byte[] raw=ProjectAudit052.read(reader,file);if(total+raw.length>ProjectAudit052.MAX_TOTAL){limited=true;break;}
    total+=raw.length;String body=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();if(body.startsWith("\ufeff"))body=body.substring(1);scanned++;
    if(body.contains("-----BEGIN ")&&body.contains("PRIVATE KEY-----")){limited=true;continue;}
    List<GodotMissing055.Hit> hits;
    if(file.toLowerCase(Locale.ROOT).endsWith(".gd")){
     hits=new ArrayList<>();if(body.contains("\"\"\"")||body.contains("'''")){limited=true;continue;}
     String[] lines=body.split("\\r\\n|\\r|\\n",-1);
     for(int i=0;i<lines.length;i++){
      if(i>=3000||hits.size()>=50){limited=true;break;}
      Matcher m=ScriptAssets052.CALL.matcher(lines[i]);if(!m.matches()){m=ScriptAssets052.EXTENDS.matcher(lines[i]);if(!m.matches())continue;}
      hits.add(new GodotMissing055.Hit(i+1,m.group(2),false));
     }
    }else{GodotMissing055.Scan scan=GodotMissing055.scan(body);hits=scan.hits;limited|=scan.partial;}
    for(GodotMissing055.Hit h:hits)if(target.equals(h.ref)){matches++;if(details!=null&&matches==1){details.file=file;details.line=h.line;details.uid=h.uid;}if(rows.size()<12)rows.add("• "+ProjectAudit052.label(file)+":"+h.line+(h.uid?" (ma UID)":""));}
   }catch(Exception e){failed++;}
  }
  if(details!=null){details.present=present;details.limited=limited||failed>0||matches>12;details.matches=matches;}
  String answer="Jawne odwołania do "+target+": "+matches+". Plik: "+(present?"istnieje":"brak")+"; sprawdzono "+scanned+" plików Godot; niedostępne: "+failed+".";
  if(!rows.isEmpty())answer+="\n"+String.join("\n",rows);
  if(limited||failed>0||matches>12)answer+="\nWynik ograniczony; nie sprawdzono wszystkich deklaracji.";
  return answer+"\nTylko dokładne proste literały preload/load/extends i nagłówki ext_resource; UID, dynamiczne ścieżki i inne odwołania mogą ukrywać użycie. Brak wyniku nie oznacza, że plik można usunąć. Niczego nie zmieniłem.";
 }
}
