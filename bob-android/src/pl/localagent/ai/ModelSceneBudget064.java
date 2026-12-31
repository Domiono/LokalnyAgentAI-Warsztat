package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.text.Normalizer;
import java.util.regex.*;
final class ModelSceneBudget064{
 static final String BAD="Nie mam potwierdzonego modelu GLB z poprzedniej odpowiedzi. Najpierw utwórz model w rozmowie.";
 static long[] request(String text){
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceFirst("[?!. ]+$","");
  if(t.matches("czy ten model (?:3d )?nadaje sie do (?:mojej )?gry na telefon(?:ie)?"))return new long[]{1,0};
  Matcher m=Pattern.compile("(?:czy|sprawdz(?: mi)?) ([1-9][0-9]{0,3}) takich modeli (?:nada sie do (?:mojej )?gry na telefon(?:ie)?|w (?:mojej )?grze na telefon(?:ie)?)(?: z budzetem ([1-9][0-9]{0,8}) trojkatow)?").matcher(t);
  return m.matches()?new long[]{Long.parseLong(m.group(1)),m.group(2)==null?0:Long.parseLong(m.group(2))}:null;
 }
 static String report(File cache,byte[] archive,long count,long budget)throws Exception{
  ProjectModelSave064.Result r=ProjectModelSave064.extract(cache,archive);GlbScene060.Metrics s=r.metrics;
  if(!s.triangleModes)throw new IOException(BAD);
  GlbTexture058.Metrics t=new GlbTexture058.Metrics();File f=File.createTempFile("scene-budget-",".glb",cache);
  try{GlbFit062.write(f,r.raw);try(FileInputStream in=new FileInputStream(f)){GlbTexture058.inspect(in.getChannel(),t);}}finally{f.delete();}
  long tri=Math.multiplyExact(s.triangles,count),pr=Math.multiplyExact((long)s.primitives,count);
  StringBuilder out=new StringBuilder("Sprawdziłem rzeczywisty GLB z poprzedniej odpowiedzi: "+s.triangles+" trójkątów, "+s.primitives+" prymitywów w jednej kopii.\n"+count+" kopii: "+tri+" trójkątów, "+pr+" prymitywów przed odrzucaniem niewidocznych obiektów i LOD.");
  if(t.skipped==0)out.append("\nTekstury z mipmapami (RGBA8): "+t.mips+" B przy współdzieleniu tych samych obrazów; "+Math.multiplyExact(t.mips,count)+" B przy osobnych kopiach. To szacunek samych obrazów.");
  else out.append("\nNie potwierdziłem wszystkich tekstur; nie szacuję ich pełnej pamięci.");
  if(budget>0)out.append("\nBudżet "+budget+" trójkątów: "+(tri<=budget?"poniżej lub równy limitowi (zapas "+(budget-tri)+").":"przekroczony o "+(tri-budget)+"."));
  else out.append("\nBez budżetu całej sceny nie mogę potwierdzić, czy model wystarczy na telefon.");
  return out.append("\nTo nie jest pomiar FPS, pamięci GPU ani narzutów renderowania. Instancjonowanie, LOD, cienie i pozostałe obiekty wpływają na wynik. Plik pozostaje bez zmian.").toString();
 }
}
