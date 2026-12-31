package pl.localagent.ai;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.*;
import org.json.*;
import android.content.SharedPreferences;
/** Exact durable new-PNG or PCM-WAV receipt. Never creates or alters a project file. */
final class ArtifactReceipt068{
 static final String KEY="local_artifact_receipt068",WAV_KEY="local_wav_receipt068";
 static final Set<String> FIELDS=new HashSet<>(Arrays.asList("goal_sha","project","plan_sha","source","source_sha","output","output_sha","size","width","height"));
 static final Set<String> OBS_FIELDS=new HashSet<>(Arrays.asList("project","source","source_sha","output","output_sha","size","width","height"));
 static final Set<String> WAV_FIELDS=new HashSet<>(Arrays.asList("goal_sha","project","plan_sha","source","source_sha","output","output_sha","size","format","source_frames","frames","rate","channels","lead","tail"));
 static final Set<String> WAV_OBS_FIELDS=new HashSet<>(Arrays.asList("project","source","source_sha","output","output_sha","size","format","source_frames","frames","rate","channels","lead","tail"));
 interface Store {String load()throws Exception;void save(String raw)throws Exception;void clear()throws Exception;boolean cas(String expected,String raw)throws Exception;}
 interface Observe {JSONObject inspect()throws Exception;}
 static class PrefStore implements Store{
  final SharedPreferences prefs;final String key;PrefStore(SharedPreferences p){this(p,KEY);}PrefStore(SharedPreferences p,String k){if(!KEY.equals(k)&&!WAV_KEY.equals(k))throw new IllegalArgumentException("receipt key");prefs=p;key=k;}
  public String load(){return prefs.getString(key,null);}
  public void save(String value)throws IOException{if(!prefs.edit().putString(key,value).commit())throw new IOException("Receipt not saved");}
  public void clear()throws IOException{if(!prefs.edit().remove(key).commit())throw new IOException("Receipt not cleared");}
  public boolean cas(String expected,String raw)throws IOException{synchronized(ArtifactReceipt068.class){if(!Objects.equals(expected,prefs.getString(key,null)))return false;SharedPreferences.Editor edit=prefs.edit();if(raw==null)edit.remove(key);else edit.putString(key,raw);if(!edit.commit())throw new IOException("Receipt not committed");return true;}}

 }
 static Set<String> keys(JSONObject o){Set<String> out=new HashSet<>();Iterator<String> it=o.keys();while(it.hasNext())out.add(it.next());return out;}
 static boolean hex(Object x,int n){return x instanceof String&&((String)x).matches("[a-f0-9]{"+n+"}");}
 static boolean path(Object value){return path(value,".png");}
 static boolean path(Object value,String ext){if(!(value instanceof String))return false;String p=(String)value;if(!GoalFlow068.lexical(p)||!p.toLowerCase(Locale.ROOT).endsWith(ext))return false;for(int i=0;i<p.length();i++)if(p.charAt(i)<32||p.charAt(i)==127)return false;for(String part:p.split("/",-1))if(part.endsWith(" ")||part.endsWith(".")||part.matches("(?i)(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\\..*)?"))return false;return true;}
 static String norm(String p){return Normalizer.normalize(p,Normalizer.Form.NFC).toLowerCase(Locale.ROOT);}
 static JSONObject validateSpec(JSONObject s)throws Exception{
  if(s==null)throw new IOException("receipt spec fields");Set<String> requiredWav=new HashSet<>(WAV_FIELDS);requiredWav.add("spec_sha");boolean wav=keys(s).equals(requiredWav)&&"wav".equals(s.opt("format"));
  Set<String> required=new HashSet<>(wav?WAV_FIELDS:FIELDS);required.add("spec_sha");if(!keys(s).equals(required))throw new IOException("receipt spec fields");
  for(String k:Arrays.asList("goal_sha","project","plan_sha","source_sha","output_sha","spec_sha"))if(!hex(s.opt(k),64))throw new IOException("receipt digest");
  String ext=wav?".wav":".png";if(!path(s.opt("source"),ext)||!path(s.opt("output"),ext)||norm(s.getString("source")).equals(norm(s.getString("output"))))throw new IOException("new separate artifact required");
  if(!(s.opt("size") instanceof Integer)||s.getInt("size")<(wav?46:33)||s.getInt("size")>8*1024*1024)throw new IOException("size");
  if(wav){for(String k:Arrays.asList("source_frames","frames","rate","channels","lead","tail"))if(!(s.opt(k) instanceof Integer))throw new IOException("frames");int src=s.getInt("source_frames"),frames=s.getInt("frames"),rate=s.getInt("rate"),ch=s.getInt("channels"),lead=s.getInt("lead"),tail=s.getInt("tail");if(rate<8000||rate>96000||(ch!=1&&ch!=2)||frames<1||lead<0||tail<0||(long)lead+tail<1||src!=(long)frames+lead+tail||s.getInt("size")!=44L+2L*ch*frames||44L+2L*ch*src>8*1024*1024)throw new IOException("frames");}
  else for(String k:Arrays.asList("width","height"))if(!(s.opt(k) instanceof Integer)||s.getInt(k)<16||s.getInt(k)>1024)throw new IOException("dimensions");
  JSONObject content=new JSONObject(s.toString());content.remove("spec_sha");if(!GoalContract068.digest(content).equals(s.optString("spec_sha")))throw new IOException("spec digest");return s;
 }
 static JSONObject spec(String goal,String project,String plan,String source,String sourceSha,String output,String outputSha,int size,int width,int height)throws Exception{
  JSONObject s=new JSONObject().put("goal_sha",goal).put("project",project).put("plan_sha",plan).put("source",source).put("source_sha",sourceSha).put("output",output).put("output_sha",outputSha).put("size",size).put("width",width).put("height",height);s.put("spec_sha",GoalContract068.digest(s));return validateSpec(s);
 }
 static JSONObject wavSpec(String goal,String project,String plan,String source,String sourceSha,String output,String outputSha,int size,int sourceFrames,int frames,int rate,int channels,int lead,int tail)throws Exception{
  JSONObject s=new JSONObject().put("format","wav").put("goal_sha",goal).put("project",project).put("plan_sha",plan).put("source",source).put("source_sha",sourceSha).put("output",output).put("output_sha",outputSha).put("size",size).put("source_frames",sourceFrames).put("frames",frames).put("rate",rate).put("channels",channels).put("lead",lead).put("tail",tail);s.put("spec_sha",GoalContract068.digest(s));return validateSpec(s);
 }
 static void storeSpec(Store store,JSONObject spec)throws Exception{if(store instanceof PrefStore&&("wav".equals(spec.opt("format"))!=WAV_KEY.equals(((PrefStore)store).key)))throw new IOException("receipt kind");}
 static JSONObject load(Store store)throws Exception{
  String raw=store.load();if(raw==null)return null;if(raw.getBytes(StandardCharsets.UTF_8).length>4096)throw new IOException("receipt size");JSONObject row=new JSONObject(raw);String phase=row.optString("phase"),reason=row.optString("reason");
  if(!keys(row).equals(new HashSet<>(Arrays.asList("id","spec","phase","reason","recovered")))||!hex(row.opt("id"),32)||!(row.opt("phase") instanceof String)||!(row.opt("reason") instanceof String)||!(row.opt("recovered") instanceof Boolean)||!Arrays.asList("prepared","writing","verified","blocked").contains(phase)||!Arrays.asList("","cancelled_before_write","output_unconfirmed").contains(reason)||phase.equals("blocked")!=!reason.isEmpty()||row.optBoolean("recovered")&&!phase.equals("verified"))throw new IOException("receipt state");validateSpec(row.getJSONObject("spec"));storeSpec(store,row.getJSONObject("spec"));return row;
 }
 static JSONObject save(Store store,JSONObject row,String expected)throws Exception{String raw=GoalContract068.canonical(row);if(raw.getBytes(StandardCharsets.UTF_8).length>4096)throw new IOException("receipt limit");if(!store.cas(expected,raw))throw new IOException("receipt changed");return row;}
 static JSONObject current(Store store,JSONObject spec)throws Exception{validateSpec(spec);JSONObject row=load(store);if(row==null||!GoalContract068.canonical(spec).equals(GoalContract068.canonical(row.getJSONObject("spec"))))throw new IOException("exact receipt required");return row;}
 static JSONObject prepare(Store store,JSONObject spec)throws Exception{validateSpec(spec);storeSpec(store,spec);JSONObject old=load(store);if(old!=null&&(!"verified".equals(old.optString("phase"))||GoalContract068.canonical(spec).equals(GoalContract068.canonical(old.getJSONObject("spec")))||norm(spec.getString("output")).equals(norm(old.getJSONObject("spec").getString("output")))))throw new IOException("existing receipt; inspect/discard explicitly");return save(store,new JSONObject().put("id",UUID.randomUUID().toString().replace("-","")).put("spec",new JSONObject(spec.toString())).put("phase","prepared").put("reason","").put("recovered",false),old==null?null:GoalContract068.canonical(old));}
 static JSONObject beginWrite(Store store,JSONObject spec)throws Exception{JSONObject row=current(store,spec);if(!"prepared".equals(row.optString("phase")))throw new IOException("not prepared; no duplicate write");String previous=GoalContract068.canonical(row);return save(store,row.put("phase","writing"),previous);}
 static JSONObject verify(Store store,JSONObject spec,Observe observe,boolean recovery)throws Exception{
  JSONObject row=current(store,spec);String phase=row.getString("phase");if(!Arrays.asList("writing","verified").contains(phase)||phase.equals("verified")&&!recovery)throw new IOException("no eligible receipt");boolean ok=false;String previous=GoalContract068.canonical(row);JSONObject expected=row.getJSONObject("spec");
  try{Set<String> fields="wav".equals(expected.optString("format"))?WAV_OBS_FIELDS:OBS_FIELDS;JSONObject got=observe.inspect();ok=got!=null&&keys(got).equals(fields);if(ok)for(String k:fields)if(!Objects.equals(got.opt(k),expected.opt(k))){ok=false;break;}}catch(Exception failed){ok=false;}
  if(!ok)return save(store,row.put("phase","blocked").put("reason","output_unconfirmed").put("recovered",false),previous);if(phase.equals("verified")){if(!Objects.equals(previous,store.load()))throw new IOException("receipt changed");return row;}return save(store,row.put("phase","verified").put("reason","").put("recovered",recovery),previous);
 }
 static JSONObject cancel(Store store,JSONObject spec)throws Exception{JSONObject row=current(store,spec);if("prepared".equals(row.optString("phase"))){String previous=GoalContract068.canonical(row);return save(store,row.put("phase","blocked").put("reason","cancelled_before_write").put("recovered",false),previous);}return row;}
 static void discard(Store store,JSONObject spec)throws Exception{JSONObject row=current(store,spec);if(!store.cas(GoalContract068.canonical(row),null))throw new IOException("receipt changed");}
}
