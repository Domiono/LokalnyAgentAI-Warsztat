package pl.localagent.ai;
import java.io.IOException;
import java.util.*;
import java.util.regex.*;
/** Strict JSON shape comparison; no values or arrays' contents reported. */
final class JsonShape052{
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj)\\s+(?:strukturę|strukture|schemat)\\s+(?:plików\\s+|plikow\\s+|json\\s+)?([A-Za-z0-9_./-]{1,160}\\.json)\\s+(?:i|oraz)\\s+([A-Za-z0-9_./-]{1,160}\\.json)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;
 }
 static Map<String,String> shape(String source)throws IOException{
  JsonFormat052.validate(source);Map<String,String> out=new TreeMap<>();walk(new StaticCheck051.Json(source),out,"",0);return out;
 }
 static void walk(StaticCheck051.Json j,Map<String,String> out,String path,int depth)throws IOException{
  if(depth>64||out.size()>=1000)throw new IOException("Struktura przekracza limit.");
  j.ws();char c=j.s.charAt(j.i);String type=c=='{'?"obiekt":c=='['?"tablica":c=='"'?"tekst":c=='t'||c=='f'?"logiczna":c=='n'?"null":"liczba";
  out.put(path,type);
  if(c=='{'){j.i++;j.ws();if(j.take('}'))return;for(;;){j.ws();String key=j.string();j.ws();j.require(':');walk(j,out,path+"/"+key.replace("~","~0").replace("/","~1"),depth+1);j.ws();if(j.take('}'))return;j.require(',');}}
  else j.value(0);
 }
 static String label(String s){if(s.isEmpty())return "(korzeń)";s=s.replaceAll("[\\p{Cntrl}\\p{Cf}]","?");return s.substring(0,Math.min(140,s.length()));}
 static String report(String a,String b)throws IOException{
  Map<String,String> x=shape(a),y=shape(b);Set<String> missing=new TreeSet<>(x.keySet()),added=new TreeSet<>(y.keySet()),changed=new TreeSet<>();missing.removeAll(y.keySet());added.removeAll(x.keySet());for(String p:x.keySet())if(y.containsKey(p)&&!x.get(p).equals(y.get(p)))changed.add(p);
  StringBuilder out=new StringBuilder("Struktura JSON (pierwszy → drugi): usunięte ścieżki "+missing.size()+", nowe "+added.size()+", zmienione typy "+changed.size()+".");
  int i=0;for(String p:missing){if(i++>=4)break;out.append("\n• brak w drugim: ").append(label(p));}
  i=0;for(String p:added){if(i++>=4)break;out.append("\n• nowa: ").append(label(p));}
  i=0;for(String p:changed){if(i++>=4)break;out.append("\n• typ: ").append(label(p)).append(" — ").append(x.get(p)).append(" → ").append(y.get(p));}
  if(Math.max(missing.size(),Math.max(added.size(),changed.size()))>4)out.append("\nWyświetlam tylko pierwsze przykłady.");
  return out.append("\nPorównałem klucze i typy, nie wartości ani zawartość tablic. Nie zmieniłem plików.").toString();
 }
}
