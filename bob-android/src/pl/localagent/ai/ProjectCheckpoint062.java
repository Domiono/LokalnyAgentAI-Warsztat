package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;
import org.json.*;
final class ProjectCheckpoint062 {
 static final String KEY="project_checkpoint062";
 static final String BAD="Nie potwierdziłem punktu kontrolnego. Wymagam pełnego dostępnego spisu obsługiwanego kodu (maks. 100 plików, 80 kB na plik i 4 MiB łącznie), bez danych dostępowych. Poprzedni punkt bez zmian.";
 static final String MISSING="Nie ma punktu kontrolnego tego projektu. Napisz „Zapisz punkt kontrolny kodu projektu”.";
 static String request(String t){String s=NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(Arrays.asList("zapisz punkt kontrolny kodu projektu","zapisz stan kodu projektu").contains(s))return "save";
  if(Arrays.asList("porownaj kod projektu z punktem kontrolnym","co zmienilo sie w kodzie projektu","sprawdz zmiany kodu od punktu kontrolnego").contains(s))return "compare";return null;}
 static boolean eligible(String p){return p.toLowerCase(Locale.ROOT).matches(".*\\.(py|gd|java|kt|js|ts|cpp|c|h|hpp|cs)");}
 static boolean safe(String p){if(!eligible(p)||!p.matches("[A-Za-z0-9_-][A-Za-z0-9_./-]{0,159}")||PersonalMemory.sensitive(p)||!ProjectReadPolicy.scrub(p).equals(p))return false;
  for(String x:p.split("/",-1))if(x.isEmpty()||x.startsWith("."))return false;return true;}
 static JSONObject snapshot(ProjectAudit052.Reader read,List<String> files,boolean limited)throws Exception{
  TreeSet<String> paths=new TreeSet<>();for(String p:files)if(eligible(p)&&!paths.add(p))throw new IOException(BAD);
  if(limited||paths.size()>100)throw new IOException(BAD);JSONObject d=new JSONObject();long total=0;
  for(String p:paths){if(!safe(p))throw new IOException(BAD);byte[] raw=ProjectAudit052.read(read,p);total+=raw.length;
   String text=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw)).toString();
   if(total>4*1024*1024||text.indexOf(0)>=0||!ProjectReadPolicy.scrub(text).equals(text))throw new IOException(BAD);d.put(p,ProjectAudit052.hash(raw));}
  return d;
 }
 static JSONObject load(String raw)throws Exception{
  if(raw==null||raw.length()>150000)throw new IOException(BAD);JSONObject d=new JSONObject(raw);if(d.length()>4)throw new IOException(BAD);
  Iterator<String> keys=d.keys();while(keys.hasNext()){String k=keys.next();JSONObject v=d.getJSONObject(k);if(!k.matches("[a-f0-9]{64}")||v.length()>100)throw new IOException(BAD);
   Iterator<String> it=v.keys();while(it.hasNext()){String p=it.next();Object sha=v.get(p);if(!safe(p)||!(sha instanceof String)||!((String)sha).matches("[a-f0-9]{64}"))throw new IOException(BAD);}}
  return d;
 }
 static class Result{String raw,answer;Result(String r,String a){raw=r;answer=a;}}
 static Set<String> keys(JSONObject d){Set<String> result=new TreeSet<>();Iterator<String> it=d.keys();while(it.hasNext())result.add(it.next());return result;}
 static Result apply(String raw,String key,String mode,JSONObject now){
  try{JSONObject d=load(raw);if(!key.matches("[a-f0-9]{64}"))throw new IOException(BAD);
   if(mode.equals("save")){if((!d.has(key)&&d.length()>=4)||now.length()==0)return new Result(null,BAD);d.put(key,now);return new Result(d.toString(),"Zapisano punkt kontrolny: "+now.length()+" plików kodu. Tylko względne nazwy i SHA-256, bez treści plików. To nie kopia zapasowa; poprzedni punkt tego projektu zastąpiony. Niczego nie zmieniłem w projekcie.");}
   if(!d.has(key))return new Result(null,MISSING);
   JSONObject old=d.getJSONObject(key);Set<String> added=keys(now),removed=keys(old);added.removeAll(keys(old));removed.removeAll(keys(now));Set<String> changed=new TreeSet<>();for(String p:keys(now))if(old.has(p)&&!old.getString(p).equals(now.getString(p)))changed.add(p);
   StringBuilder b=new StringBuilder("Od punktu kontrolnego kodu: dodane "+added.size()+", usunięte "+removed.size()+", zmienione "+changed.size()+", bez zmian "+(now.length()-added.size()-changed.size())+".");
   String[] names={"Dodane","Usunięte","Zmienione"};List<Set<String>> rows=Arrays.asList(added,removed,changed);for(int i=0;i<3;i++){Set<String> row=rows.get(i);if(row.isEmpty())continue;List<String> vals=new ArrayList<>(row);b.append("\n").append(names[i]).append(": ").append(String.join(", ",vals.subList(0,Math.min(8,vals.size())))).append(vals.size()>8?" (+ kolejne)":"");}
   return new Result(null,b.append("\nPorównanie nazw i SHA-256, nie ocena jakości kodu. Zmiana nazwy może wyglądać jak usunięcie i dodanie. Punkt kontrolny pozostaje bez zmian.").toString());
  }catch(Exception e){return new Result(null,BAD);}
 }
}
