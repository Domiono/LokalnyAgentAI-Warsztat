package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class JsonSchema056 {
 static final Set<String> TYPES=new HashSet<>(Arrays.asList("string","number","boolean","object","array","null"));
 static final Set<String> ROOT=new HashSet<>(Arrays.asList("type","properties","required","additionalProperties"));
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|zweryfikuj)\\s+json\\s+([A-Za-z0-9_./-]{1,160}\\.json)\\s+(?:według|wedlug)\\s+schematu\\s+([A-Za-z0-9_./-]{1,160}\\.json)[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static String report(String a,String b)throws Exception{
  JsonFormat052.validate(a);JsonFormat052.validate(b);JSONObject doc=new JSONObject(a),schema=new JSONObject(b);
  if(!"object".equals(schema.opt("type"))||doc.length()>1000)throw new IOException("unsupported");
  for(Iterator<String> i=schema.keys();i.hasNext();)if(!ROOT.contains(i.next()))throw new IOException("unsupported");
  Object propsRaw=schema.has("properties")?schema.get("properties"):new JSONObject(),reqRaw=schema.has("required")?schema.get("required"):new JSONArray(),extra=schema.has("additionalProperties")?schema.get("additionalProperties"):Boolean.TRUE;
  if(!(propsRaw instanceof JSONObject)||!(reqRaw instanceof JSONArray)||!(extra instanceof Boolean))throw new IOException("unsupported");
  JSONObject props=(JSONObject)propsRaw;JSONArray req=(JSONArray)reqRaw;if(props.length()>200||req.length()>200)throw new IOException("limit");
  Set<String> required=new LinkedHashSet<>();List<String> missing=new ArrayList<>(),wrong=new ArrayList<>();int unexpected=0;
  for(int n=0;n<req.length();n++){Object key=req.get(n);if(!(key instanceof String)||((String)key).isEmpty()||((String)key).length()>140||!required.add((String)key))throw new IOException("required");if(!doc.has((String)key))missing.add((String)key);}
  Map<String,String> shapes=JsonShape052.shape(a);
  Map<String,String> translated=new HashMap<>();translated.put("tekst","string");translated.put("liczba","number");translated.put("logiczna","boolean");translated.put("obiekt","object");translated.put("tablica","array");translated.put("null","null");
  for(Iterator<String> i=props.keys();i.hasNext();){String k=i.next();Object d=props.get(k);if(k.isEmpty()||k.length()>140||!(d instanceof JSONObject))throw new IOException("properties");JSONObject rule=(JSONObject)d;Object type=rule.opt("type");if(rule.length()!=1||!(type instanceof String)||!TYPES.contains(type))throw new IOException("properties");if(doc.has(k)&&!type.equals(translated.get(shapes.get("/"+k.replace("~","~0").replace("/","~1")))))wrong.add(k);}
  if(!(Boolean)extra)for(Iterator<String> i=doc.keys();i.hasNext();)if(!props.has(i.next()))unexpected++;
  StringBuilder out=new StringBuilder("Kontrola JSON według schematu: brak wymaganych pól "+missing.size()+", błędne typy "+wrong.size()+", niedozwolone dodatkowe pola "+unexpected+".");
  for(String k:missing.subList(0,Math.min(8,missing.size())))if(k.matches("[A-Za-z0-9_.-]{1,64}"))out.append("\n• brak: ").append(k);
  for(String k:wrong.subList(0,Math.min(8,wrong.size())))if(k.matches("[A-Za-z0-9_.-]{1,64}"))out.append("\n• typ: ").append(k);
  return out.append("\nObsługiwany podzbiór: obiekt główny, properties.type, required, additionalProperties (true/false). Bez sprawdzania zagnieżdżonych wartości, bez odczytu zewnętrznych schematów i bez zapisu.").toString();
 }
}
