package pl.localagent.ai;
import android.content.SharedPreferences;
import java.lang.reflect.Proxy;
import java.util.*;
final class TestSpatialQaPreference075{
 static SharedPreferences p(Map<String,Object> vals,List<String> calls){return (SharedPreferences)Proxy.newProxyInstance(SharedPreferences.class.getClassLoader(),new Class[]{SharedPreferences.class},(x,m,a)->{
  String k=(String)a[0];calls.add(m.getName()+":"+k+":"+a[1]);
  if(m.getName().equals("getBoolean")&&k.equals("local_geometry_pilot_opt_in070")&&Boolean.FALSE.equals(a[1])){Object v=vals.containsKey(k)?vals.get(k):a[1];return (Boolean)v;}
  if(m.getName().equals("getString")&&k.equals("chat_history")&&"[]".equals(a[1])){Object v=vals.containsKey(k)?vals.get(k):a[1];return (String)v;}
  throw new AssertionError("unexpected getter/write/private access");});}
 static void ok(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{List<String> calls=new ArrayList<>();SpatialQaPreference075.Snapshot first=SpatialQaPreference075.checked(p(new HashMap<>(),calls));ok(!first.enabled&&first.historyCount==0);ok(calls.equals(Arrays.asList("getBoolean:local_geometry_pilot_opt_in070:false","getString:chat_history:[]")));Map<String,Object> m=new HashMap<>();m.put("local_geometry_pilot_opt_in070",false);m.put("chat_history","[]");ok(first.same(SpatialQaPreference075.checked(p(m,new ArrayList<>()))));
  int held=0;for(Object[] bad:new Object[][]{{"local_geometry_pilot_opt_in070",true},{"local_geometry_pilot_opt_in070","false"},{"chat_history","[{}]"},{"chat_history","invalid"},{"chat_history",null},{"chat_history",true},{"chat_history","x".repeat(4097)}}){Map<String,Object> v=new HashMap<>(m);v.put((String)bad[0],bad[1]);try{SpatialQaPreference075.checked(p(v,new ArrayList<>()));throw new AssertionError("invalid state accepted");}catch(Exception e){held++;}}ok(held==7);System.out.println("PASS exact public SharedPreferences default/getters, absent/persisted false+empty parity, seven invalid/nonempty/malformed/wrong-type held; mock JVM only, no native or raw files");}
}
