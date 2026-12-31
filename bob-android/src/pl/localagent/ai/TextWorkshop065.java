package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
import org.json.*;

final class TextWorkshop065{
 static final int LIMIT=4000;
 static final String HOLD="Nie ma aktualnego tekstu do redakcji. Napisz: Tekst do redakcji: ... lub poproś o tekst i wróć do niego.";
 static final String BAD="Nie zmieniłem tekstu. Wskaż dokładny fragment, akapit lub nowe brzmienie.";
 static final String MULTI="Fragment występuje więcej niż raz. Dopisz „wszędzie” albo „pierwsze wystąpienie”; niczego nie zmieniłem.";
 static final String PRIVATE="Nie zapisuję tu danych dostępowych. Użyj zwykłego tekstu bez nich.";
 static final String NO_UNDO="Nie widzę wcześniejszej wersji tego tekstu w bieżącej rozmowie.";
 static final String QUOTE="(?:„([^”]{1,180})”|\"([^\"]{1,180})\")",MODE="(wszędzie|wszedzie|pierwsze wystąpienie|pierwsze wystapienie)";
 static final Pattern IMPORT=Pattern.compile("(?isu)(?:tekst do redakcji|oto mój tekst|oto moj tekst):[ \\t]*(.*)"),REPLACE=Pattern.compile("(?iu)w (?:tym |ostatnim )?tek(?:ś|s)cie zamie(?:ń|n) (?:"+MODE+" )?"+QUOTE+" na "+QUOTE+"[.!?]?"),DELETE=Pattern.compile("(?iu)usu(?:ń|n) z (?:tego |ostatniego )?tekstu (?:"+MODE+" )?fragment "+QUOTE+"[.!?]?"),PARAGRAPH=Pattern.compile("(?iu)usu(?:ń|n) z (?:tego |ostatniego )?tekstu akapit (?:nr )?([1-9][0-9]?)[.!?]?"),APPEND=Pattern.compile("(?iu)dodaj na ko(?:ń|n)cu (?:tego |ostatniego )?tekstu "+QUOTE+"[.!?]?");
 static final class Cmd{String mode,key,value,scope;Cmd(String m,String k,String v,String s){mode=m;key=k;value=v;scope=s;}}
 static String group(Matcher m,int a,int b){return m.group(a)==null?m.group(b):m.group(a);}
 static String mode(String m){return m==null?"one":NaturalChat.fold(m);}
 static Cmd request(String text){
  if(text==null||text.length()>8000)return null;String t=text.trim();Matcher m=IMPORT.matcher(t);if(m.matches())return new Cmd("import",m.group(1),null,"one");
  m=REPLACE.matcher(t);if(m.matches())return new Cmd("replace",group(m,2,3),group(m,4,5),mode(m.group(1)));
  m=DELETE.matcher(t);if(m.matches())return new Cmd("replace",group(m,2,3),"",mode(m.group(1)));
  m=PARAGRAPH.matcher(t);if(m.matches())return new Cmd("paragraph",m.group(1),null,"one");
  m=APPEND.matcher(t);if(m.matches())return new Cmd("append",group(m,1,2),null,"one");
  if(Arrays.asList("cofnij ostatnia redakcje tekstu","cofnij zmiane tekstu").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","")))return new Cmd("undo",null,null,"one");
  return null;
 }
 static boolean valid(String s){if(s==null||s.length()<1||s.length()>LIMIT||s.trim().isEmpty()||PersonalMemory.sensitive(s)||!ProjectReadPolicy.scrub(s).equals(s))return false;for(int i=0;i<s.length();i++){char c=s.charAt(i);if(c<32&&c!='\n'&&c!='\r'&&c!='\t')return false;}return true;}
 static String digest(String s)throws Exception{return ArtifactPhoto.sha(s.getBytes(StandardCharsets.UTF_8));}
 static class Draft{String text;JSONObject anchor;Draft(String t,JSONObject a){text=t;anchor=a;}}
 static class Result{String text;JSONObject anchor;Result(String t,JSONObject a){text=t;anchor=a;}}
 static String version(JSONObject a){String v=a.optString("draft_version065","");return v.isEmpty()||v.matches("[a-f0-9]{32}")?v:null;}
 static JSONObject repairAnchor(Draft d)throws Exception{return new JSONObject().put("kind","text_repair065").put("draft_digest065",digest(d.text)).put("draft_version065",version(d.anchor));}
 static Draft find(JSONArray history,String wanted,String wantedVersion)throws Exception{
  if(wanted==null||!wanted.matches("[a-f0-9]{64}")||wantedVersion!=null&&!wantedVersion.isEmpty()&&!wantedVersion.matches("[a-f0-9]{32}"))return null;
  Draft found=null;
  for(int i=history.length()-1;i>=Math.max(0,history.length()-40);i--){JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset",false))break;JSONObject a=row.optJSONObject("anchor");String t=row.optString("content",null);
   if("assistant".equals(row.optString("role"))&&a!=null&&"writing".equals(a.optString("kind"))&&valid(t)&&wanted.equals(digest(t))&&version(a)!=null&&(wantedVersion==null||wantedVersion.equals(version(a)))){
    if(found!=null&&!found.anchor.toString().equals(a.toString()))return null;found=new Draft(t,a);
   }
  }return found;
 }
 static Draft current(JSONArray history,JSONObject a)throws Exception{
  if(a==null)return null;JSONObject row=history.optJSONObject(history.length()-1);
  if(row==null||row.optBoolean("context_reset",false)||!"assistant".equals(row.optString("role")))return null;
  if("writing".equals(a.optString("kind"))){String t=row.optString("content",null);return valid(t)?new Draft(t,a):null;}
  if("text_repair065".equals(a.optString("kind")))return find(history,a.optString("draft_digest065",null),a.optString("draft_version065",null));
  return null;
 }
 static Result failed(String message,Draft old)throws Exception{return new Result(message,old==null?null:repairAnchor(old));}
 static Result apply(JSONArray history,JSONObject a,Cmd c)throws Exception{
  if(c.mode.equals("import"))return valid(c.key)?new Result(c.key,new JSONObject().put("kind","writing").put("draft_digest065",digest(c.key)).put("draft_version065",UUID.randomUUID().toString().replace("-",""))):failed(PersonalMemory.sensitive(c.key)?PRIVATE:BAD,null);
  Draft old=current(history,a);if(old==null)return failed(HOLD,null);
  if(c.mode.equals("undo")){Draft prev=find(history,old.anchor.optString("previous_digest065",null),old.anchor.optString("previous_version065",null));return prev==null?failed(NO_UNDO,old):new Result(prev.text,prev.anchor);}
  String s=old.text,next;
  if(c.mode.equals("replace")){
   if(c.key.isEmpty()||c.key.equals(c.value))return failed(BAD,old);
   int pos=0,n=0,first=s.indexOf(c.key);while((pos=s.indexOf(c.key,pos))>=0){n++;pos+=c.key.length();}
   if(n==0)return failed(BAD,old);if(n>1&&c.scope.equals("one"))return failed(MULTI,old);
   next=c.scope.equals("wszedzie")?s.replace(c.key,c.value):s.substring(0,first)+c.value+s.substring(first+c.key.length());
  }else if(c.mode.equals("append"))next=s+"\n\n"+c.key;
  else if(c.mode.equals("paragraph")){
   Matcher m=Pattern.compile("\\r?\\n[ \\t]*\\r?\\n(?:[ \\t]*\\r?\\n)*").matcher(s);List<Integer> starts=new ArrayList<>(),ends=new ArrayList<>();starts.add(0);while(m.find()){ends.add(m.start());starts.add(m.end());}ends.add(s.length());
   int k=Integer.parseInt(c.key);if(k<1||k>starts.size()||starts.size()<2)return failed(BAD,old);for(int i=0;i<starts.size();i++)if(s.substring(starts.get(i),ends.get(i)).trim().isEmpty())return failed(BAD,old);
   int start=k==starts.size()?ends.get(k-2):starts.get(k-1),end=k==starts.size()?ends.get(k-1):starts.get(k);next=s.substring(0,start)+s.substring(end);
  }else return failed(BAD,old);
  if(!valid(next)||next.equals(s))return failed(PersonalMemory.sensitive(next)?PRIVATE:BAD,old);
  return new Result(next,new JSONObject().put("kind","writing").put("draft_digest065",digest(next)).put("draft_version065",UUID.randomUUID().toString().replace("-","")).put("previous_digest065",digest(s)).put("previous_version065",version(old.anchor)));
 }
}
