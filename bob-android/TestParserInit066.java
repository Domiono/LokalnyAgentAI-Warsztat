package pl.localagent.ai;
import java.lang.reflect.*;
import org.json.*;
/** Run against the exact built app DEX on Android ART (not desktop regex).
 * Reflection keeps this smoke test independent of source compilation and avoids
 * accidentally compiling different parser code than the candidate APK. */
public final class TestParserInit066 {
 static void check(boolean ok,String label){if(!ok)throw new AssertionError(label);}
 static Class<?> cls(String name)throws ClassNotFoundException{return Class.forName("pl.localagent.ai."+name,true,TestParserInit066.class.getClassLoader());}
 static Object invoke(String name,String method,Class<?>[] sig,Object... args)throws Exception{
  Method m=cls(name).getDeclaredMethod(method,sig);m.setAccessible(true);
  try{return m.invoke(null,args);}catch(InvocationTargetException e){Throwable cause=e.getCause();throw new AssertionError(name+"."+method,cause);}
 }
 public static void main(String[] args)throws Exception{
  check(args.length>=30,"all current 066 classes required");
  int count=0;for(String name:args){cls(name);count++;System.out.println("initialized "+name);}
  Class<?>[] string={String.class};
  check(invoke("CreativeChoice066","parse",string,"Cześć")==null,"ordinary greeting stays ordinary");
  check(invoke("CreativeChoice066","parse",string,"Napisz opis: Pierwszy tekst testowy.")==null,"ordinary writing not creative choice");
  check(invoke("CreativeChoice066","parse",string,"Zrób zdjęcie i model 3D domu")!=null,"shared creative choice");
  check("model3d".equals(invoke("CreativeIntent","explicit",string,"Zrób model 3d krzesła")),"ordinary chair intent");
  check(invoke("SourceDocument066","request",string,"Przeczytaj dokument Regulamin ze źródła S1")!=null,"document route");
  JSONObject cap=(JSONObject)invoke("SourceDocument066","capture",string,"  Ala\tma\u00a0kota\u202f dziś\u0085.\n\nZmiana\u2028tekstu\nBłąd\u0000kontrolny");
  JSONArray lines=cap.getJSONArray("lines");
  check(lines.length()==2&&lines.getJSONArray(0).getInt(0)==1&&"Ala ma kota dziś .".equals(lines.getJSONArray(0).getString(1)),"Unicode whitespace normalization");
  check(lines.getJSONArray(1).getInt(0)==3&&"Zmiana tekstu".equals(lines.getJSONArray(1).getString(1)),"line index and separator");
  check(cap.getBoolean("limited"),"unsafe control skipped");
  System.out.println("PASS actual Android class initialization: "+count+" classes, greeting/writing/creative choice/chair/document dispatch and Unicode document capture");
 }
}
