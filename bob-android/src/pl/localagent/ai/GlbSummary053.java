package pl.localagent.ai;
import java.util.regex.*;
import org.json.*;
final class GlbSummary053{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:model(?:\\s+3D)?|metadane\\s+modelu)\\s+(?:GLB\\s+)?w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String report(JSONObject d)throws Exception{
  String[] keys={"file_bytes","meshes","primitives","vertices_referenced","triangle_count_estimate","materials","textures","skins","animations"};long[] n=new long[keys.length];for(int i=0;i<keys.length;i++){n[i]=d.getLong(keys[i]);if(n[i]<0||n[i]>1000000000000L)throw new IllegalArgumentException("Niepotwierdzone metadane.");}
  JSONArray ex=d.optJSONArray("external_references");
  return "GLB 2.0: "+n[0]+" B; siatki: "+n[1]+"; prymitywy: "+n[2]+"; odwołania do wierzchołków: "+n[3]+"; szacowane trójkąty: "+n[4]+".\nMateriały: "+n[5]+"; tekstury: "+n[6]+"; skiny: "+n[7]+"; animacje: "+n[8]+".\nZewnętrzne odwołania (ograniczony spis): "+(ex==null?0:ex.length())+". Nie pobrałem URI, nie renderowałem ani nie weryfikowałem topologii. To tylko metadane JSON.";
 }
}
