package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class GltfExternal056{
 interface Size{Long size(String path)throws Exception;}
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+(?:zasoby|odwołania|odwolania|tekstury i bufory)\\s+(?:modelu\\s+)?gltf\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.gltf)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String local(String path,Object uri){
  if(!(uri instanceof String)||((String)uri).length()>300)return null;
  String u=((String)uri).replace("%20"," ");if(u.startsWith("./"))u=u.substring(2);
  if(!u.matches("[A-Za-z0-9_./ -]{1,240}"))return null;
  for(String p:u.split("/",-1))if(p.isEmpty()||p.startsWith(".")||p.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*"))return null;
  int i=path.lastIndexOf('/');return (i>=0?path.substring(0,i+1):"")+u;
 }
 static String report(String source,String path,Size size)throws Exception{
  JsonFormat052.validate(source);JSONObject doc=new JSONObject(source),asset=doc.optJSONObject("asset");if(asset==null||!"2.0".equals(asset.optString("version")))throw new IOException("version");
  int total=0,ok=0,missing=0,shortBuf=0,embedded=0,unknown=0;List<String> details=new ArrayList<>();
  for(String category:Arrays.asList("buffers","images")){
   JSONArray rows=doc.optJSONArray(category);if(rows==null){if(doc.has(category))throw new IOException("array");continue;}if(rows.length()>100)throw new IOException("limit");
   for(int i=0;i<rows.length();i++){
    total++;JSONObject obj=rows.optJSONObject(i);Object uri=obj==null?null:obj.opt("uri");
    if(uri instanceof String&&((String)uri).startsWith("data:")||category.equals("images")&&obj!=null&&(uri==null||uri==JSONObject.NULL)&&obj.opt("bufferView") instanceof Integer){embedded++;continue;}
    String p=local(path,uri);if(p==null){unknown++;continue;}
    Long n;try{n=size.size(p);}catch(Exception e){unknown++;continue;}
    String state;
    if(n==null){missing++;state="brak";}
    else if(n<0){unknown++;continue;}
    else if(category.equals("buffers")){
     Object declared=obj.opt("byteLength");if(!(declared instanceof Integer||declared instanceof Long)||((Number)declared).longValue()<0){unknown++;continue;}
     long b=((Number)declared).longValue();if(n<b){shortBuf++;state="za krótki ("+n+" B < "+b+" B)";}else{ok++;continue;}
    }else{ok++;continue;}
    if(details.size()<12)details.add("• "+category+"["+i+"] — "+p+": "+state);
   }
  }
  String out="glTF 2.0: odwołania "+total+"; lokalne dostępne "+ok+", brak pliku "+missing+", za krótkie bufory "+shortBuf+", osadzone deklaracje "+embedded+", niepotwierdzone "+unknown+".";
  if(!details.isEmpty())out+="\n"+String.join("\n",details);
  if(missing+shortBuf>details.size())out+="\nLista skrócona.";
  return out+"\nTylko metadane plików i deklaracji; bez pobierania URI, dekodowania grafik, walidacji geometrii czy zmiany projektu.";
 }
}
