package pl.localagent.ai;
import java.io.*;
import java.nio.channels.*;
import java.util.*;
import java.util.regex.*;
final class GlbPhoneAudit062{
 static final String BAD="Nie potwierdziłem modelu GLB do audytu. Wybierz folder z tym plikiem.";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:przeanalizuj|sprawdź|sprawdz|oceń|ocen)\\s+(?:model\\s+)?([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(?:pod\\s+kątem\\s+wydajności\\s+na\\s+telefonie|pod\\s+katem\\s+wydajnosci\\s+na\\s+telefonie|na\\s+telefon|na\\s+telefonie)(?:\\s+z\\s+budżetem\\s+([1-9][0-9]{0,3})\\s+MiB\\s+i\\s+([1-9][0-9]{0,6})\\s+trójkątów|\\s+z\\s+budzetem\\s+([1-9][0-9]{0,3})\\s+MiB\\s+i\\s+([1-9][0-9]{0,6})\\s+trojkatow)?[?!]?").matcher(text.trim());if(!m.matches())return null;return new String[]{m.group(1),m.group(2)!=null?m.group(2):m.group(4)!=null?m.group(4):"0",m.group(3)!=null?m.group(3):m.group(5)!=null?m.group(5):"0"};}
 static String inspect(FileChannel ch,String path,long mem,long tri)throws Exception{
  long size=ch.size();GlbScene060.Metrics s=new GlbScene060.Metrics();GlbTexture058.Metrics t=new GlbTexture058.Metrics();GlbIndices059.Metrics i=new GlbIndices059.Metrics();GlbUv061.Metrics u=new GlbUv061.Metrics();
  try{GlbScene060.inspect(ch,null,null,s);}catch(Exception e){s=null;}
  try{GlbTexture058.inspect(ch,t);}catch(Exception e){t=null;}
  try{GlbIndices059.inspect(ch,i);}catch(Exception e){i=null;}
  try{GlbUv061.inspect(ch,u);}catch(Exception e){u=null;}
  if(ch.size()!=size||(s==null&&t==null&&i==null&&u==null))throw new IOException(BAD);
  StringBuilder out=new StringBuilder("Audyt modelu na telefon: "+ProjectReadPolicy.scrub(path)+" ("+size+" B).");
  if(s!=null)out.append("\nGeometria sceny: "+(s.triangleModes?Long.toString(s.triangles):"niepotwierdzone")+" trójkątów w instancjach, "+s.instances+" instancji, "+s.positions+" używanych pozycji.");
  else out.append("\nGeometria sceny: niepotwierdzona (np. skinning, morph, rozszerzenie lub limit).");
  if(t!=null)out.append("\nTekstury: "+t.checked+" unikalnych osadzonych nagłówków, "+t.skipped+" pominiętych; RGBA8 "+t.total+" B, z mipmapami "+t.mips+" B (szacunek sprawdzonej części).");
  else out.append("\nTekstury: niepotwierdzony budżet nagłówków PNG/JPEG.");
  if(i!=null)out.append("\nIndeksy: "+i.checked+" prymitywów poprawnych zakresowo, "+i.invalid+" błędnych, "+i.held+" niepotwierdzonych (m.in. nieindeksowane).");
  else out.append("\nIndeksy: niepotwierdzone.");
  if(u!=null)out.append("\nUV0: "+u.vertices+" par, "+u.bad+" NaN/Inf, "+u.flat+"/"+u.triangles+" trójkątów z zerowym polem UV, "+u.unknown+" nieocenionych trójkątów, "+u.held+" niepotwierdzonych prymitywów.");
  else out.append("\nUV0: niepotwierdzone.");
  if(mem>0){String mt=t==null||t.skipped!=0?"niepotwierdzony":t.mips>mem*1048576L?"przekroczony":"w zakresie";String qt=s==null||!s.triangleModes?"niepotwierdzony":s.triangles>tri?"przekroczony":"w zakresie";out.append("\nBudżet użytkownika: tekstury "+mem+" MiB z mipmapami — "+mt+"; trójkąty w instancjach "+tri+" — "+qt+".");}
  else out.append("\nNie podano docelowego budżetu; nie orzekam, czy model jest wystarczająco lekki.");
  out.append("\nZalecenia:");
  if(i!=null&&i.invalid>0)out.append("\n• Najpierw popraw błędne indeksy siatki, zanim będziesz ją upraszczać.");
  if(u!=null&&u.bad>0)out.append("\n• Popraw nieliczbowe współrzędne UV0; mogą zaburzać mapowanie.");
  if(u!=null&&u.flat>0)out.append("\n• Skontroluj trójkąty z zerowym polem UV; nie zawsze oznaczają widoczny błąd.");
  if(mem>0&&t!=null&&t.skipped==0&&t.mips>mem*1048576L)out.append("\n• Zmniejsz rozdzielczość największych tekstur lub rozważ odpowiednią kompresję GPU, potem porównaj jakość.");
  if(tri>0&&s!=null&&s.triangleModes&&s.triangles>tri)out.append("\n• Przygotuj LOD lub uprość siatkę z kontrolą sylwetki i materiałów.");
  if(s==null||!s.triangleModes||t==null||t.skipped>0||i==null||i.held>0||u==null||u.held>0)out.append("\n• Niepełny zakres: sprawdź pominięte dane w edytorze; nie traktuj wyniku jako pełnego potwierdzenia.");
  return out.append("\n• Ostatecznie zmierz FPS i pamięć GPU w docelowej scenie na telefonie.\nTo statyczny audyt lokalnych bajtów, nie test telefonu, renderowania ani pamięci GPU. Nie zmieniam pliku.").toString();
 }
}
