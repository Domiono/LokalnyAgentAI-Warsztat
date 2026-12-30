package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.*;
final class AssetAutoaudit061{
 static final String BAD="Nie potwierdziłem audytu. Wybierz folder zawierający project.godot.";
 static final String HOLD="Nie przygotowałem poprawki: nie ma dokładnie jednego jednoznacznego, obsługiwanego braku w skrypcie GDScript.";
 static String request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(Arrays.asList("sprawdz brakujace zasoby godot","znajdz brakujace zasoby godot","sprawdz brakujace zasoby w projekcie godot").contains(t))return "read";
  if(Arrays.asList("znajdz i napraw brakujace zasoby godot","napraw brakujace zasoby godot","znajdz i napraw brakujace zasoby w projekcie godot").contains(t))return "repair";
  return null;
 }
 static final class Hit{String file,ref;int line;boolean uid;Hit(String f,int l,String r,boolean u){file=f;line=l;ref=r;uid=u;}}
 static final class Result{
  int scanned,failed,missing,unconfirmed;boolean limited;List<Hit> rows=new ArrayList<>();
  Hit target(){if(missing!=1||limited||unconfirmed!=0||rows.size()!=1)return null;Hit h=rows.get(0);return !h.uid&&h.file.toLowerCase(Locale.ROOT).endsWith(".gd")&&h.ref.startsWith("res://")&&AssetRepair061.validRel(h.ref.substring(6))?h:null;}
  String report(){String out="Audyt jawnych brakujących zasobów Godot: "+missing+". Sprawdzono "+scanned+" plików skryptów/scen; niedostępne "+failed+", niepotwierdzone odwołania "+unconfirmed+".";
   for(Hit h:rows)out+="\n• "+ProjectAudit052.label(h.file)+":"+h.line+" — "+ProjectAudit052.label(h.ref)+(h.uid?" (ma UID)":"");
   if(limited)out+="\nWynik ograniczony; nie sprawdzono wszystkich deklaracji.";
   return out+"\nTylko jawne proste literały i nagłówki; nie analizuję dynamicznych ścieżek ani wykonania Godot.";
  }
 }
 static Result scan(ProjectAudit052.Reader reader,List<String> files,boolean limited,ScriptAssets052.Exists exists)throws Exception{
  Result r=new Result();r.limited=limited;int total=0;Collections.sort(files);
  for(int j=0;j<files.size();j++){
   if(j>=ProjectAudit052.LIMIT){r.limited=true;break;}String file=files.get(j);
   try{
    byte[] raw=ProjectAudit052.read(reader,file);if(total+raw.length>ProjectAudit052.MAX_TOTAL){r.limited=true;break;}total+=raw.length;
    String body=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();if(body.startsWith("\ufeff"))body=body.substring(1);r.scanned++;
    if(body.contains("-----BEGIN ")&&body.contains("PRIVATE KEY-----")){r.limited=true;continue;}
    List<GodotMissing055.Hit> hits;
    if(file.toLowerCase(Locale.ROOT).endsWith(".gd")){
     hits=new ArrayList<>();if(body.contains("\"\"\"")||body.contains("'''")){r.limited=true;continue;}
     String[] lines=body.split("\\r\\n|\\r|\\n",-1);
     for(int i=0;i<lines.length;i++){
      if(i>=3000||hits.size()>=50){r.limited=true;break;}
      Matcher m=ScriptAssets052.CALL.matcher(lines[i]);if(!m.matches()){m=ScriptAssets052.EXTENDS.matcher(lines[i]);if(!m.matches())continue;}
      hits.add(new GodotMissing055.Hit(i+1,m.group(2),false));
     }
    }else{GodotMissing055.Scan s=GodotMissing055.scan(body);hits=s.hits;r.limited|=s.partial;}
    for(GodotMissing055.Hit h:hits){
     if(!SceneSummary053.printable(h.ref)){r.unconfirmed++;continue;}
     boolean has;try{has=exists.file(h.ref.substring(6));}catch(Exception e){r.unconfirmed++;continue;}
     if(!has){r.missing++;if(r.rows.size()<12)r.rows.add(new Hit(file,h.line,h.ref,h.uid));}
    }
   }catch(Exception e){r.failed++;}
  }
  r.limited|=r.failed>0||r.missing>12;return r;
 }
}
