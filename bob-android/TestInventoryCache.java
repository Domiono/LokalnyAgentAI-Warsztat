package pl.localagent.ai;
import java.util.*;
import java.time.*;
import java.time.format.*;
final class TestInventoryCache {
 static void eq(long a,long b){if(a!=b)throw new AssertionError(a+" != "+b);}
 public static void main(String[] args)throws Exception{
  long now=1000000;Map<String,String> base=new HashMap<>();
  base.put("cache-control","public,max-age=50");base.put("date",DateTimeFormatter.RFC_1123_DATE_TIME.format(Instant.ofEpochSecond(now-20).atZone(ZoneOffset.UTC)));base.put("age","40");
  eq(InventoryCache.ttl(base,now),10);
  for(String forbidden:Arrays.asList("private","no-store","no-cache","max-age=20")){Map<String,String> h=new HashMap<>(base);h.put("cache-control",h.get("cache-control")+","+forbidden);eq(InventoryCache.ttl(h,now),0);}
  for(String key:Arrays.asList("set-cookie","vary","age","date")){Map<String,String> h=new HashMap<>(base);h.put(key,"invalid");eq(InventoryCache.ttl(h,now),0);}
  byte[] bytes={1,2,3};for(int i=0;i<4;i++)InventoryCache.put("root"+i,bytes,30,0);
  if(InventoryCache.get("root0",1)!=null||InventoryCache.get("root1",1)==null||InventoryCache.get("root1",30_000_000_000L)!=null||InventoryCache.get("other",1)!=null)throw new AssertionError("cache bounds");
  System.out.println("PASS: Java explicit cache headers, exact-root LRU and expiry");
 }
}
