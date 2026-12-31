package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class TopicRecall065{
 static final String MISSING="Nie widzę pasującej zwykłej rozmowy w zachowanej historii. Nie sięgam poza jej granicę ani do poprzedniego kontekstu.";
 static final String HOLD="Nie potwierdziłem tego wyboru w bieżącej historii. Wskaż temat ponownie.";
 static class Cmd{String mode,query;int n;Cmd(String m,String q,int i){mode=m;query=q;n=i;}}
 static Cmd request(String text,JSONObject a){
  if(text==null||text.length()>160)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  Matcher m=Pattern.compile("(?:wrocmy do (?:rozmowy o|tematu)|wroc do rozmowy o|przypomnij (?:mi )?(?:rozmowe o|co mowilismy o)) (.{3,80})").matcher(t);
  if(m.matches()&&!PersonalMemory.sensitive(m.group(1)))return new Cmd("topic",m.group(1),0);
  if(a==null)return null;
  if("topic_choices065".equals(a.optString("kind"))){m=Pattern.compile("(?:wybieram |temat )?([1-3])").matcher(t);if(m.matches())return new Cmd("choice",null,Integer.parseInt(m.group(1)));}
  if("topic_recall065".equals(a.optString("kind"))&&Arrays.asList("otworz przypomniany tekst","wroc do przypomnianego tekstu").contains(t))return new Cmd("open",null,0);
  return null;
 }
 static class Row{String key,user,answer,kind;JSONObject anchor;Row(String k,String u,String a,String t,JSONObject j){key=k;user=u;answer=a;kind=t;anchor=j;}}
 static List<Row> pairs(JSONArray h)throws Exception{
  ArrayList<Row> rows=new ArrayList<>();
  for(int i=h.length()-1;i>Math.max(0,h.length()-40);i--){
    JSONObject a=h.optJSONObject(i),u=h.optJSONObject(i-1);if(a==null||u==null)continue;if(a.optBoolean("context_reset",false)||u.optBoolean("context_reset",false))break;if(!"assistant".equals(a.optString("role"))||!"user".equals(u.optString("role")))continue;
    String answer=a.optString("content",null),user=u.optString("content",null);if(!TextWorkshop065.valid(user)||!TextWorkshop065.valid(answer))continue;
    JSONObject x=a.optJSONObject("anchor");String kind=x==null?"conversation":x.optString("kind","conversation");
    if(!Arrays.asList("writing","conversation").contains(kind)||kind.equals("conversation")&&!"chat".equals(ChatProtocol.intent(user)))continue;
    rows.add(new Row(TextWorkshop065.digest(kind+"\0"+user+"\0"+answer),user,answer,kind,x));
  }return rows;
 }
 static List<Row> select(List<Row> rows,String query){
  Set<String> wanted=TextExtract065.words(query);if(wanted.isEmpty()||wanted.size()>8)return Collections.emptyList();
  ArrayList<Row> chosen=new ArrayList<>();int top=-1;Set<String> seen=new HashSet<>();
  for(Row r:rows)if(TextExtract065.words(r.user+" "+r.answer).containsAll(wanted)){
    int score=TextExtract065.intersection(wanted,TextExtract065.words(r.user));if(score>top){top=score;chosen.clear();seen.clear();}
    if(score==top&&chosen.size()<3&&seen.add(r.key))chosen.add(r);
  }return chosen;
 }
 static TextWorkshop065.Result display(Row r)throws Exception{
  String q=r.user.length()>800?r.user.substring(0,800)+"…":r.user;
  return new TextWorkshop065.Result("Przywołana wcześniejsza rozmowa (nie nowe sprawdzenie):\nTy: "+q+"\nBob: "+r.answer+(r.kind.equals("writing")?"\nJeśli chcesz edytować dokładnie ten tekst, napisz „Otwórz przypomniany tekst”.":""),new JSONObject().put("kind","topic_recall065").put("pair_digest065",r.key));
 }
 static TextWorkshop065.Result apply(JSONArray h,JSONObject a,Cmd c)throws Exception{
  List<Row> rows=pairs(h);
  if(c.mode.equals("topic")){List<Row> found=select(rows,c.query);if(found.isEmpty())return new TextWorkshop065.Result(MISSING,null);if(found.size()==1)return display(found.get(0));
    JSONArray keys=new JSONArray();ArrayList<String> labels=new ArrayList<>();for(Row r:found){keys.put(r.key);String text=r.user.replaceAll("\\s+"," ").trim();labels.add(keys.length()+". "+(text.length()>120?text.substring(0,120)+"…":text));}
    return new TextWorkshop065.Result("Znalazłem kilka rozmów o tym temacie. Wybierz numer wcześniejszej rozmowy:\n"+String.join("\n",labels),new JSONObject().put("kind","topic_choices065").put("choices065",keys));
  }
  String key=null;
  if(a!=null&&c.mode.equals("choice")){JSONArray keys=a.optJSONArray("choices065");if(keys!=null&&keys.length()>=c.n&&keys.length()<=3){boolean ok=true;for(int i=0;i<keys.length();i++)ok&=keys.optString(i).matches("[a-f0-9]{64}");if(ok)key=keys.optString(c.n-1);}}
  else if(a!=null)key=a.optString("pair_digest065",null);
  for(Row r:rows)if(r.key.equals(key)){if(c.mode.equals("open"))return r.kind.equals("writing")?new TextWorkshop065.Result(r.answer,r.anchor):new TextWorkshop065.Result(HOLD,null);return display(r);}
  return new TextWorkshop065.Result(HOLD,null);
 }
}
