package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class ParametricRevision069 {
 static final String BAD="Nie zmieniłem wymiaru. Potrzebuję bezpośrednio poprzedniego, potwierdzonego modelu parametrycznego oraz wymiaru obsługiwanego przez jego konstrukcję. Nie zgaduję wcześniejszej bryły, nie pomijam ograniczeń i nie nadpisuję oryginału.";
 static final Map<String,String[]> FIELDS=new HashMap<>(),LABELS=new HashMap<>();
 static {FIELDS.put("panel",new String[]{"width_m","depth_m","thickness_m","columns","rows","hole_diameter_m","material"});FIELDS.put("arch",new String[]{"opening_width_m","straight_height_m","radial_thickness_m","depth_m","material"});FIELDS.put("helix",new String[]{"inner_radius_m","width_m","angle_deg","rise_m","vertical_thickness_m","material"});FIELDS.put("elbow",new String[]{"clear_width_m","clear_height_m","wall_m","axis_radius_m","angle_deg","material"});FIELDS.put("loft",new String[]{"wall_m","sections_m","material"});FIELDS.put("box",new String[]{"outer_width_m","outer_depth_m","height_m","corner_radius_m","wall_m","floor_m","material"});
  LABELS.put("panel",new String[]{"szerokosc","glebokosc","grubosc plyty","","","srednice otworow"});LABELS.put("arch",new String[]{"szerokosc otworu","wysokosc prostych bokow","grubosc promieniowa","glebokosc"});LABELS.put("helix",new String[]{"promien wewnetrzny","szerokosc","obrot","wznios","grubosc pionowa"});LABELS.put("elbow",new String[]{"szerokosc swiatla","wysokosc swiatla","grubosc scian","promien osi","kat zgiecia"});LABELS.put("loft",new String[]{"grubosc scian"});LABELS.put("box",new String[]{"szerokosc zewnetrzna","glebokosc","wysokosc","promien naroznikow","grubosc scian","grubosc dna"});}
 static final Set<String> ANGLES=new HashSet<>(Arrays.asList("obrot","kat zgiecia"));
 static final String N="([0-9]{1,3}(?:[.,][0-9]{1,2})?)",S="(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)";
 static final Pattern P=Pattern.compile("(?:zmien|ustaw) (szerokosc zewnetrzna|szerokosc swiatla|szerokosc otworu|wysokosc prostych bokow|wysokosc swiatla|grubosc promieniowa|grubosc pionowa|grubosc scian|grubosc dna|grubosc plyty|srednice otworow|promien wewnetrzny|promien naroznikow|promien osi|kat zgiecia|glebokosc|szerokosc|wysokosc|obrot|wznios) (?:tego modelu |tej bryly )?(?:na|do) "+N+"\\s*(cm|stopni|stopnie|°)"),SECTION=Pattern.compile("(?:zmien|ustaw) swiatlo przekroju ([1-8]) na "+N+"\\s*(?:x|×|na)\\s*"+N+" cm"),CENTER=Pattern.compile("(?:zmien|ustaw) srodek przekroju ([1-8]) na "+S+"\\s*/\\s*"+S+" cm");
 static class Cmd{String mode,label,unit;double value,x,y;int i;}
 static boolean marker(JSONObject a){return a!=null&&"local_chat_history".equals(a.optString("kind"))&&a.optJSONObject("parametric_revision069")!=null;}
 static Cmd request(String text,JSONObject a){String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");Matcher m=P.matcher(t);Cmd c=new Cmd();if(m.matches()){
  c.label=m.group(1);if(Arrays.asList("szerokosc","glebokosc","wysokosc").contains(c.label)&&!marker(a)&&!t.contains("tego modelu"))return null;
  c.mode="field";c.unit=m.group(3);c.value=Double.parseDouble(m.group(2).replace(',','.'))/(c.unit.equals("cm")?100:1);return c;
 }m=SECTION.matcher(t);if(m.matches())c.mode="section";else{m=CENTER.matcher(t);if(!m.matches())return null;c.mode="center";}c.i=Integer.parseInt(m.group(1))-1;c.x=AppendPart069.cm(m.group(2));c.y=AppendPart069.cm(m.group(3));return c;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static JSONArray params(String kind,byte[] archive)throws Exception{need(FIELDS.containsKey(kind)&&archive!=null&&archive.length>0&&archive.length<=ArtifactPhoto.MAX_ZIP);Map<String,byte[]> entries=SceneHostCompiler068.archive(archive,true);JSONObject r=new JSONObject(new String(entries.get("report.json"),StandardCharsets.UTF_8));JSONArray a=new JSONArray();for(String key:FIELDS.get(kind))a.put(r.get(key));need(Arrays.asList("solid","metal","wood","stone","fabric").contains(a.getString(a.length()-1)));return a;}
 static JSONObject anchor(String kind,byte[] archive)throws Exception{return new JSONObject().put("kind","local_chat_history").put("parametric_revision069",new JSONObject().put("shape",kind).put("params",params(kind,archive)).put("artifact_sha256",ArtifactPhoto.sha(archive)).put("model_invoked",false));}
 static GlbFit062.Result build(File cache,String kind,JSONArray a)throws Exception {
  GlbFit062.Result out;
  switch(kind){
   case "panel":{PerforatedPanel069.Cmd c=new PerforatedPanel069.Cmd();c.w=a.getDouble(0);c.d=a.getDouble(1);c.h=a.getDouble(2);c.cols=a.getInt(3);c.rows=a.getInt(4);c.diam=a.getDouble(5);c.material=a.getString(6);out=PerforatedPanel069.build(cache,c);break;}
   case "arch":{ArchCurve069.Cmd c=new ArchCurve069.Cmd();c.w=a.getDouble(0);c.l=a.getDouble(1);c.t=a.getDouble(2);c.d=a.getDouble(3);c.material=a.getString(4);out=ArchCurve069.build(cache,c);break;}
   case "helix":{HelixRibbon069.Cmd c=new HelixRibbon069.Cmd();c.r=a.getDouble(0);c.w=a.getDouble(1);c.deg=a.getDouble(2);c.h=a.getDouble(3);c.t=a.getDouble(4);c.material=a.getString(5);out=HelixRibbon069.build(cache,c);break;}
   case "elbow":{ElbowCurve069.Cmd c=new ElbowCurve069.Cmd();c.w=a.getDouble(0);c.h=a.getDouble(1);c.t=a.getDouble(2);c.R=a.getDouble(3);c.deg=a.getDouble(4);c.material=a.getString(5);out=ElbowCurve069.build(cache,c);break;}
   case "loft":{HollowLoft069.Cmd c=new HollowLoft069.Cmd();c.t=a.getDouble(0);c.material=a.getString(2);c.rows=new ArrayList<>();JSONArray ar=a.getJSONArray(1);for(int i=0;i<ar.length();i++){JSONArray row=ar.getJSONArray(i);need(row.length()==5);double[] x=new double[5];for(int j=0;j<5;j++)x[j]=row.getDouble(j);c.rows.add(x);}out=HollowLoft069.build(cache,c);break;}
   case "box":{RoundedBox069.Cmd c=new RoundedBox069.Cmd();c.w=a.getDouble(0);c.d=a.getDouble(1);c.H=a.getDouble(2);c.r=a.getDouble(3);c.t=a.getDouble(4);c.f=a.getDouble(5);c.material=a.getString(6);out=RoundedBox069.build(cache,c);break;}
   default:throw new IOException(BAD);
  }need(SketchEdit059.same(a,params(kind,out.archive)));return out;
 }
 static class Result{GlbFit062.Result built;JSONObject anchor;}
 static Result revise(File cache,File dir,JSONObject row,Cmd c)throws Exception {
  need(row!=null&&"assistant".equals(row.optString("role"))&&!row.optBoolean("context_reset",false)&&marker(row.optJSONObject("anchor")));JSONObject a=row.getJSONObject("anchor").getJSONObject("parametric_revision069");String kind=a.getString("shape"),hash=a.getString("artifact_sha256"),name=row.optString("archive");need(ChatMedia.validArchiveName(name)&&name.equals(hash+".zip"));File file=new File(dir,name);need(ChatMedia.matchesFile(file,ArtifactPhoto.MAX_ZIP));byte[] raw;
  try(InputStream in=new FileInputStream(file)){raw=ArtifactPhoto.readBounded(in,ArtifactPhoto.MAX_ZIP);}need(ArtifactPhoto.sha(raw).equals(hash));JSONArray old=a.getJSONArray("params");need(SketchEdit059.same(old,params(kind,raw)));SceneHostCompiler068.verify(cache,raw,true);
  JSONArray fresh=new JSONArray(old.toString());if(c.mode.equals("field")){String[] fields=LABELS.get(kind);need(fields!=null);int i=Arrays.asList(fields).indexOf(c.label);need(i>=0&&(!c.unit.equals("cm")==ANGLES.contains(c.label)));fresh.put(i,c.value);}
  else{need(kind.equals("loft")&&c.i>=0&&c.i<fresh.getJSONArray(1).length());JSONArray r=fresh.getJSONArray(1).getJSONArray(c.i);if(c.mode.equals("section"))r.put(1,c.x).put(2,c.y);else r.put(3,c.x).put(4,c.y);}
  need(!SketchEdit059.same(old,fresh));GlbFit062.Result built=build(cache,kind,fresh);JSONObject next=anchor(kind,built.archive);next.getJSONObject("parametric_revision069").put("previous_artifact_sha256",hash);built.answer="Zmieniłem tylko wskazany parametr modelu; pozostałe parametry i materiał zachowane. Oryginał pozostaje w czacie. "+built.answer;Result out=new Result();out.built=built;out.anchor=next;return out;
 }
}
