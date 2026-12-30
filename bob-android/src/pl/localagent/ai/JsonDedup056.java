package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class JsonDedup056{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:usuń|usun)\\s+identyczne\\s+(?:duplikaty\\s+kluczy|powtórzone\\s+klucze|powtorzone\\s+klucze)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.json)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static final class Entry{final int start,stop;final String value;Entry(int a,int b,String v){start=a;stop=b;value=v;}}
 static final class Result{final String text;final int count;Result(String t,int c){text=t;count=c;}}
 static Result repair(String source)throws Exception{
  if(source.length()>80000)throw new IOException("limit");StaticCheck051.Json j=new StaticCheck051.Json(source);j.ws();j.require('{');
  Map<String,List<Entry>> rows=new LinkedHashMap<>();
  while(true){
   int begin=j.i;j.ws();if(j.take('}')){if(!rows.isEmpty())throw new IOException("trailing comma");break;}
   String k=j.string();j.ws();j.require(':');j.ws();int start=j.i;j.value(0);int end=j.i;j.ws();
   boolean comma=j.take(',');if(!comma&& !j.take('}'))throw new IOException("separator");
   rows.computeIfAbsent(k,x->new ArrayList<>()).add(new Entry(begin,comma?j.i:-1,source.substring(start,end)));
   if(!comma)break;
  }
  j.ws();if(j.i!=source.length())throw new IOException("extra");
  List<Entry> remove=new ArrayList<>();
  for(Map.Entry<String,List<Entry>> x:rows.entrySet()){
   List<Entry> es=x.getValue();if(es.size()<2)continue;
   String key=x.getKey();if(!key.matches("[A-Za-z_][A-Za-z0-9_-]{0,63}")||key.toLowerCase(Locale.ROOT).matches(".*(?:pass|secret|token|key|auth|credential|permission|admin|security|access|login).*"))throw new IOException("protected");
   String value=es.get(es.size()-1).value;if(!value.matches("(?:true|false|null|-?(?:0|[1-9][0-9]*)(?:\\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)"))throw new IOException("scalar");
   for(Entry e:es)if(!value.equals(e.value))throw new IOException("different");
   for(int i=0;i<es.size()-1;i++){Entry e=es.get(i);if(e.stop<0)throw new IOException("range");remove.add(e);}
  }
  remove.sort((a,b)->Integer.compare(b.start,a.start));StringBuilder out=new StringBuilder(source);for(Entry e:remove)out.delete(e.start,e.stop);
  String next=out.toString();JsonFormat052.validate(next);return new Result(next,remove.size());
 }
}
