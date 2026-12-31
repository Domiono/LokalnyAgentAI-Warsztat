package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ResearchDrift067 {
 static final String HOLD="Najpierw wykonaj publiczny research i wskaż odczytane źródło, np. „Co zmieniło się w źródle S2?”.";
 static Integer request(String text){if(text==null||text.length()>120)return null;Matcher m=Pattern.compile("(?:co zmienilo sie w|co sie zmienilo w|sprawdz co sie zmienilo w) zrodle s([1-9])").matcher(ResearchPolicy.fold(text.trim()).replaceFirst("[ .!?]+$",""));return m.matches()?Integer.parseInt(m.group(1)):null;}
 static ResearchRefresh054.Result run(JSONObject a,int index,PublicResearch.Progress progress,PublicResearch.Preview preview){
  JSONObject old=ResearchRefresh054.target(a,index);if(old==null||ResearchAudit059.quoted(old).isEmpty())return new ResearchRefresh054.Result(HOLD,a);
  ResearchStop059.check();progress.report("Porównuję poprzedni cytat z jednym nowym odczytem…");
  try{
   PublicWeb.Page page=PublicWeb.readPage(old.getString("url"));ResearchStop059.check();if(!page.url.equals(old.getString("url")))throw new IllegalArgumentException();
   String result=ResearchChecks059.drift067(ResearchAudit059.quoted(old),page.body);
   if(result==null)throw new IllegalArgumentException();
   preview.show(page.url,page.title,"Porównanie z wcześniejszym odczytem [S"+index+"].");
   JSONObject now=new JSONObject().put("read_at_epoch_ms",CaptureTime053.now());
   String text="Porównuję cytaty [S"+index+"] z nowym odczytem tego samego adresu: "+page.url+".\nPoprzedni: "+CaptureTime053.label(old)+"\nNowy: "+CaptureTime053.label(now)+"\n"+result+"\nTo zmiana w ograniczonych odczytach, nie dowód zmiany całej strony. Poprzednie zestawienie i jego numery S pozostają bez zmian.";
   return new ResearchRefresh054.Result(text,a);
  }catch(ResearchStop059.Cancelled stop){throw stop;}catch(Exception e){ResearchStop059.check();return new ResearchRefresh054.Result("Nie potwierdziłem świeżego odczytu tego samego adresu. Poprzednie źródła zachowane.",a);}
 }
}
