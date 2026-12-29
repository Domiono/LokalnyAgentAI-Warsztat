package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.time.*;
import java.time.format.DateTimeFormatter;
/** Session-memory only HTTP freshness for successful public inventories. No page data or queries. */
final class InventoryCache {
 private static final int CAP=2*1024*1024;
 private static final LinkedHashMap<String,Entry> entries=new LinkedHashMap<>(4,0.75f,true);
 private static final class Entry {final byte[] data;final long expires;Entry(byte[] d,long e){data=d;expires=e;}}
 static long ttl(Map<String,String> h,long now){
  if(h.containsKey("set-cookie")||h.containsKey("vary")||h.getOrDefault("pragma","").toLowerCase(Locale.ROOT).contains("no-cache"))return 0;
  String cc=h.getOrDefault("cache-control","");if(cc.length()>1024||cc.contains("\""))return 0;
  boolean pub=false;int count=0;long max=0;
  for(String directive:cc.toLowerCase(Locale.ROOT).split(",")){
   String[] kv=directive.trim().split("=",2);String key=kv[0].trim();
   if(Arrays.asList("private","no-cache","no-store").contains(key))return 0;
   if(key.equals("public")&&kv.length==1)pub=true;
   if(key.equals("max-age")){if(++count!=1||kv.length!=2||!kv[1].trim().matches("[0-9]{1,10}"))return 0;max=Long.parseLong(kv[1].trim());}
  }
  if(!pub||count!=1)return 0;
  String age=h.getOrDefault("age","0");if(!age.matches("[0-9]{1,10}"))return 0;
  try{long apparent=Math.max(0,now-ZonedDateTime.parse(h.getOrDefault("date",""),DateTimeFormatter.RFC_1123_DATE_TIME).toEpochSecond());return Math.max(0,Math.min(600,max-Math.max(apparent,Long.parseLong(age))));}catch(Exception e){return 0;}
 }
 static synchronized byte[] get(String exactRoot,long now){Entry v=entries.get(exactRoot);if(v==null)return null;if(v.expires<=now){entries.remove(exactRoot);return null;}return v.data;}
 // Caller validates the actual inventory format before insertion.
 static synchronized void put(String exactRoot,byte[] data,long ttl,long now){
  if(data.length>CAP||ttl<=0)return;entries.put(exactRoot,new Entry(data,now+Math.min(ttl,600)*1_000_000_000L));while(entries.size()>3)entries.remove(entries.keySet().iterator().next());
 }
}
