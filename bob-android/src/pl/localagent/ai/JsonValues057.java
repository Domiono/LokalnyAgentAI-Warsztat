package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.math.BigDecimal;
final class JsonValues057{
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj)\\s+(?:wartości|wartosci)\\s+json\\s+([A-Za-z0-9_./-]{1,160}\\.json)\\s+(?:i|oraz)\\s+([A-Za-z0-9_./-]{1,160}\\.json)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static final class Rec{final String type;final Object value;Rec(String t,Object v){type=t;value=v;}boolean same(Rec r){return "number".equals(type)?((BigDecimal)value).compareTo((BigDecimal)r.value)==0:Objects.equals(value,r.value);}}
 static Map<String,Rec> records(String source)throws Exception{JsonFormat052.validate(source);Map<String,Rec> out=new TreeMap<>();walk(new StaticCheck051.Json(source),out,"",0);return out;}
 static void walk(StaticCheck051.Json j,Map<String,Rec> out,String path,int depth)throws Exception{
  if(depth>64||out.size()>=1000||path.length()>1024)throw new IOException("limit");j.ws();char c=j.s.charAt(j.i);
  if(c=='{'){out.put(path,new Rec("object",null));j.i++;j.ws();if(j.take('}'))return;
   for(;;){j.ws();String key=j.string();j.ws();j.require(':');walk(j,out,path+"/"+key.replace("~","~0").replace("/","~1"),depth+1);j.ws();if(j.take('}'))return;j.require(',');}}
  else if(c=='['){out.put(path,new Rec("array",null));j.i++;j.ws();if(j.take(']'))return;int i=0;
   for(;;){walk(j,out,path+"/"+(i++),depth+1);j.ws();if(j.take(']'))return;j.require(',');}}
  else if(c=='"')out.put(path,new Rec("string",j.string()));
  else if(c=='n'){j.literal("null");out.put(path,new Rec("null",null));}
  else if(c=='t'||c=='f'){j.literal(c=='t'?"true":"false");out.put(path,new Rec("boolean",c=='t'));}
  else{int start=j.i;j.number();String token=j.s.substring(start,j.i);if(token.length()>128)throw new IOException("number");BigDecimal n=new BigDecimal(token);if(Math.abs((long)n.scale())>10000)throw new IOException("number");out.put(path,new Rec("number",n));}
 }
 static String safeLabel(String p){if(p.isEmpty())return "(korzeń)";if(!p.matches("(?:/[A-Za-z0-9_.~-]{1,32}){1,8}")||Pattern.compile("(?i)secret|token|password|haslo|credential|private|api[_-]?key|pesel|pin|karta").matcher(p).find()||!ProjectReadPolicy.scrub(p).equals(p))return null;return p;}
 static String report(String a,String b)throws Exception{
  Map<String,Rec> x=records(a),y=records(b);int left=0,right=0,types=0,changes=0;List<String> labels=new ArrayList<>();
  for(Map.Entry<String,Rec> e:x.entrySet()){String p=e.getKey();Rec q=y.get(p);if(q==null){left++;continue;}Rec r=e.getValue();if(!r.type.equals(q.type)){types++;continue;}if(!r.type.equals("array")&&!r.type.equals("object")&&!r.same(q)){changes++;String l=safeLabel(p);if(l!=null)labels.add(l);}}
  for(String p:y.keySet())if(!x.containsKey(p))right++;
  StringBuilder out=new StringBuilder("Wartości JSON: zmienione wartości skalarne "+changes+", zmienione typy "+types+", ścieżki tylko w pierwszym "+left+", tylko w drugim "+right+".");
  for(String label:labels.subList(0,Math.min(8,labels.size())))out.append("\n• zmiana: ").append(label);
  if(labels.size()!=changes||labels.size()>8)out.append("\nNie pokazuję pozostałych lub chronionych ścieżek.");
  return out.append("\nPorównuję zdekodowane teksty, liczby dziesiętne dokładnie, tablice według indeksu od zera; kolejność kluczy obiektów bez znaczenia. Nie ujawniam wartości i nie zmieniam plików.").toString();
 }
}
