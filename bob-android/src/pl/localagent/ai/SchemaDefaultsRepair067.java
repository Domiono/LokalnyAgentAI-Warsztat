package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;

final class SchemaDefaultsRepair067{
 static final String BAD="Nie potwierdziłem jednej bezpiecznej poprawki konfiguracji. Wymagam lokalnego schematu, poprawnych istniejących pól i jawnych wartości domyślnych wszystkich braków. Niczego nie zmieniłem.",STALE="Konfiguracja, schemat lub zakres projektu zmieniły się podczas kontroli. Ponów polecenie.",BUSY="Najpierw zatwierdź lub odrzuć oczekującą poprawkę.",NAME="[A-Za-z0-9_./-]{1,160}\\.json";
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:napraw|uzupełnij|uzupelnij|popraw)\\s+(?:json|konfigurację|konfiguracje)\\s+("+NAME+")\\s+(?:według|wedlug)\\s+schematu\\s+("+NAME+")[?!]?").matcher(text.trim());
  if(m.matches())return new String[]{m.group(1),m.group(2)};
  String t=NaturalChat.fold(text);if(Pattern.compile("\\b(napraw|uzupelnij|popraw)\\b").matcher(t).find()&&Pattern.compile("\\b(konfigurac\\w*|json)\\b").matcher(t).find()&&Pattern.compile("\\b(wedlug|zgodnie ze) schemat\\w*\\b").matcher(t).find())return new String[0];return null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static JSONObject checked(String text)throws Exception{JsonFormat052.validate(text);need(ProjectReadPolicy.scrub(text).equals(text));return new JSONObject(text);}
 static String jsonValue(Object v)throws IOException{
  if(v==JSONObject.NULL)return "null";
  if(v instanceof String)return JSONObject.quote((String)v);
  if(v instanceof Number||v instanceof Boolean||v instanceof JSONObject||v instanceof JSONArray)return v.toString();
  throw new IOException(BAD);
 }
 static String kind(Object v){if(v==JSONObject.NULL)return "null";if(v instanceof Boolean)return "boolean";if(v instanceof Number)return "number";if(v instanceof String)return "string";if(v instanceof JSONArray)return "array";return "object";}
 static class Edit{String next;List<String> keys;Edit(String n,List<String> k){next=n;keys=k;}}
 static Edit prepare(String config,String schema)throws Exception{
  JSONObject doc=checked(config),spec=checked(schema),props=spec.optJSONObject("properties");JSONArray req=spec.optJSONArray("required");
  if(props==null){need(!spec.has("properties"));props=new JSONObject();}
  if(req==null){need(!spec.has("required"));req=new JSONArray();}
  JSONObject plain=new JSONObject(schema),plainProps=new JSONObject();plain.put("properties",plainProps);
  for(Iterator<String> it=props.keys();it.hasNext();){String k=it.next();JSONObject rule=props.optJSONObject(k);need(rule!=null&&rule.has("type")&&(rule.length()==1||rule.length()==2&&rule.has("default")));plainProps.put(k,new JSONObject().put("type",rule.get("type")));}
  String old=JsonSchema056.report(config,plain.toString());List<String> missing=new ArrayList<>();
  for(int i=0;i<req.length();i++){String k=req.getString(i);if(!doc.has(k))missing.add(k);}
  need(old.contains("brak wymaganych pól "+missing.size()+", błędne typy 0, niedozwolone dodatkowe pola 0."));
  if(missing.isEmpty())return null;need(missing.size()<=8);Map<String,Object> defaults=new LinkedHashMap<>();
  for(String k:missing){need(k.matches("[A-Za-z0-9_.-]{1,64}")&&ProjectReadPolicy.scrub(k+": x").equals(k+": x"));JSONObject rule=props.optJSONObject(k);need(rule!=null&&rule.has("default"));Object v=rule.get("default");need(!(v instanceof JSONObject)&&!(v instanceof JSONArray)&&kind(v).equals(rule.getString("type")));
   if(v instanceof String)need(((String)v).length()<=256&&!((String)v).matches("(?s).*[\\x00-\\x1F].*"));
   if(v instanceof Number){double number=((Number)v).doubleValue();need(Double.isFinite(number)&&Math.abs(number)<=1e12);}defaults.put(k,v);
  }
  int end=config.length()-1;while(end>=0&&Character.isWhitespace(config.charAt(end)))end--;need(end>=0&&config.charAt(end)=='}');int at=end;while(at>0&&Character.isWhitespace(config.charAt(at-1)))at--;
  boolean multi=config.contains("\n");String nl=config.contains("\r\n")?"\r\n":"\n",indent="  ";
  Matcher m=Pattern.compile("(?m)^([ \\t]+)\"").matcher(config);if(m.find())indent=m.group(1);
  StringJoiner fields=new StringJoiner(multi?","+nl+indent:", ");
  for(Map.Entry<String,Object> e:defaults.entrySet())fields.add(JSONObject.quote(e.getKey())+": "+jsonValue(e.getValue()));
  String first=multi?(doc.length()>0?",":"")+nl+indent:doc.length()>0?", ":"";
  String next=config.substring(0,at)+first+fields+config.substring(at);JSONObject after=checked(next);need(after.length()==doc.length()+defaults.size());
  for(Iterator<String> it=doc.keys();it.hasNext();){String k=it.next();need(after.has(k)&&jsonValue(doc.get(k)).equals(jsonValue(after.get(k))));}
  for(Map.Entry<String,Object> e:defaults.entrySet())need(jsonValue(after.get(e.getKey())).equals(jsonValue(e.getValue())));
  need(JsonSchema056.report(next,plain.toString()).contains("brak wymaganych pól 0, błędne typy 0, niedozwolone dodatkowe pola 0."));return new Edit(next,missing);
 }
 static class Result{String answer,path,next,source,marker;Result(String a,String p,String n,String s,String m){answer=a;path=p;next=n;source=s;marker=m;}}
 static Result scan(String text,List<String> listing,String project,ProjectAudit052.Reader reader)throws Exception{
  Set<String> paths=new TreeSet<>(listing);String[] req=request(text);need(req!=null);List<String[]> pairs=new ArrayList<>();
  if(req.length==2)pairs.add(req);else for(String p:paths)if(p.endsWith(".schema.json")){String config=p.substring(0,p.length()-12)+".json";if(paths.contains(config))pairs.add(new String[]{config,p});}
  need(!pairs.isEmpty()&&pairs.size()<=24);List<Result> results=new ArrayList<>();Map<String,byte[]> marks=new TreeMap<>();long total=0;
  for(String[] pair:pairs){String p=pair[0],s=pair[1];need(!p.equals(s)&&!p.endsWith(".schema.json")&&paths.contains(p)&&paths.contains(s));
   byte[] a=ProjectAudit052.read(reader,p),b=ProjectAudit052.read(reader,s);total+=a.length+b.length;need(total<=2000000);marks.put(p,a);marks.put(s,b);String source=TraceAudit052.text(a);Edit edit=prepare(source,TraceAudit052.text(b));
   if(edit!=null)results.add(new Result("Konfiguracja "+ProjectAudit052.label(p)+": brakuje "+edit.keys.size()+" wymaganych pól ("+String.join(", ",edit.keys)+"). Schemat "+ProjectAudit052.label(s)+" podaje dla nich jawne wartości domyślne. Przygotowałem wyłącznie dodanie tych pól, zachowując istniejące bajty; kontrola schematu po zmianie: 0 braków, 0 błędnych typów, 0 niedozwolonych dodatkowych pól. Zatwierdź zapis. Nie uruchomiłem projektu.",p,edit.next,source,null));
  }
  need(results.size()==1);Result r=results.get(0);StringBuilder marker=new StringBuilder(project).append('\n').append(text).append('\n');for(String p:paths)marker.append(p).append('\n');
  for(Map.Entry<String,byte[]> e:marks.entrySet()){need(Arrays.equals(e.getValue(),ProjectAudit052.read(reader,e.getKey())));marker.append(e.getKey()).append('=').append(ExampleMemory059.digest(TraceAudit052.text(e.getValue()))).append('\n');}
  r.marker=ExampleMemory059.digest(marker.toString()+r.path+"\n"+ExampleMemory059.digest(r.next));return r;
 }
}
