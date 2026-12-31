package pl.localagent.ai;
import java.util.*;
import org.json.*;
final class DiagnosisFallback065 {
 static final String PREFIX="Model programistyczny niedostępny. Zrobiłem ograniczoną diagnozę lokalną bez modelu. ";
 static boolean eligible(String tool,String text){return "diagnosis".equals(tool)||("programming".equals(tool)&&DiagnosisProtocol.symptom(text));}
 interface Reader{String read(String path)throws Exception;}
 static DiagnosisEvidence065.Report report(DiagnosisProtocol.Scan scan,Reader reader,boolean limited)throws Exception{
  Set<String> used=new TreeSet<>();StringBuilder out=new StringBuilder(PREFIX+"Nie uruchomiłem ani nie zmieniłem kodu.");int count=0;
  for(DiagnosisProtocol.Candidate c:scan.candidates){
   if(c.score<=0||count>=3)continue;
   count++;used.add(c.path);String source=reader.read(c.path);out.append("\nPodejrzany plik: ").append(ProjectAudit052.label(c.path));
   for(int j=0;j<Math.min(2,c.exam.dependencies.length());j++){JSONObject e=c.exam.dependencies.getJSONObject(j);String caller=e.getString("caller");used.add(caller);out.append("\nJawne wywołanie z ").append(ProjectAudit052.label(caller)).append(":").append(e.getInt("line")).append(".");}
   if(c.path.toLowerCase(Locale.ROOT).endsWith(".py")){
    PythonLexical063.Result r=PythonLexical063.scan(source);
    if(r.status.equals("error"))out.append("\nRozpoznany błąd leksykalny Python: wiersz ").append(r.line).append(", ").append(r.detail).append(".");
    else if(r.status.equals("held"))out.append("\nKontrola leksykalna niepełna.");
    else out.append("\nNie wykryłem niedomkniętych nawiasów ani napisów.");
    out.append(" Android: kontrola leksykalna, nie pełny parser.");
   }else out.append("\nTylko powiązanie nazwy lub zależności; brak parsera w tej kontroli.");
  }
  if(count==0)out.append("\nNie znalazłem pliku powiązanego z objawem; podaj dodatkowy szczegół.");
  if(limited||scan.skipped>0)out.append("\nZakres odczytu ograniczony.");
  out.append("\nTo wskazówki do dalszej diagnozy, nie potwierdzenie przyczyny objawu ani naprawa.");
  return new DiagnosisEvidence065.Report(out.toString(),used);
 }
}
