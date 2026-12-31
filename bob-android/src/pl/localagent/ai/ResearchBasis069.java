package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact displayed quote-to-source binding, no model/network or invented rationale. */
final class ResearchBasis069 {
 static final String BASE="Podstawa poprzedniej odpowiedzi: dokładnie pokazane cytaty z rzeczywiście odczytanych źródeł.",HOLD="Nie potwierdziłem konkretnego cytatu przypisanego do źródła w tej poprzedniej odpowiedzi. Nie zgaduję podstawy ani nie pobierałem stron ponownie.";
 static final Set<String> ASK=new HashSet<>(Arrays.asList("skad to wiesz","a skad to wiesz","na czym opierasz odpowiedz","na jakiej podstawie to piszesz","na jakiej podstawie to twierdzisz","ktory fragment to potwierdza"));
 static final Pattern HEADER=Pattern.compile("^(?:Krótka definicja z odczytanej strony )?\\[S([1-9])\\](?:\\s*:\\s*|\\s+|$)(.*)$"),URL=Pattern.compile("https://[^\\s]+");
 static final class Item {final int source;final String quote;final JSONObject row;Item(int s,String v,JSONObject r){source=s;quote=v;row=r;}}
 static void add(List<Item> out,Set<String> seen,List<ResearchAudit059.Source> rows,int i,String line){
  ResearchAudit059.Source row=rows.get(i-1);List<String> quotes=new ArrayList<>();
  for(String v:row.parts)if(line.contains("„"+v+"”")&&ResearchReport068.safe(v))quotes.add(v);
  quotes.sort(Comparator.comparingInt(v->line.indexOf("„"+v+"”")));
  for(String v:quotes)if(seen.add(i+"|"+v))out.add(new Item(i,v,row.row));
 }
 static List<Item> visible(JSONObject a,String previous){
  List<Item> out=new ArrayList<>();if(previous==null||previous.isEmpty()||previous.length()>20000)return out;
  List<ResearchAudit059.Source> rows=ResearchAudit059.sources(a);Set<String> seen=new HashSet<>();int bound=0;
  for(String raw:previous.split("\\n")){
   String line=raw.trim();Matcher m=HEADER.matcher(line);
   if(m.matches()){
    int i=Integer.parseInt(m.group(1));String rest=m.group(2);bound=0;if(i>rows.size()||Pattern.compile("\\[S[1-9]\\]").matcher(rest.replaceAll("„[^”]*”","")).find())continue;
    String url=rows.get(i-1).row.optString("url");int quoteAt=rest.indexOf('„');
    Matcher refs=URL.matcher(quoteAt<0?rest:rest.substring(0,quoteAt));boolean wrong=false;
    while(refs.find()){String u=refs.group();if(!u.equals(url)&&!u.replaceFirst("[.,;:]+$","").equals(url))wrong=true;}
    if(wrong)continue;bound=i;
    if(!rest.startsWith("Nagłówek sekcji")&&!rest.startsWith("Tabela "))add(out,seen,rows,i,rest);
    continue;
   }
   if(bound==0)continue;
   if(line.startsWith("• „")||line.startsWith("Cytat z treści: „"))add(out,seen,rows,bound,line);
   else if(!(line.startsWith("Odczyt zapisany:")||line.startsWith("Publikacja:")||line.startsWith("Aktualizacja:")||line.startsWith("Nagłówek sekcji")))bound=0;
  }
  return new ArrayList<>(out.subList(0,Math.min(7,out.size())));
 }
 static String answer(JSONObject a,String previous){
  List<Item> items=visible(a,previous);if(items.isEmpty())return HOLD;
  StringBuilder out=new StringBuilder(BASE);
  for(Item x:items.subList(0,Math.min(6,items.size())))out.append("\n").append(ResearchTrace068.quoteLine(x.source,x.quote,x.row));
  if(items.size()>6)out.append("\nPokazuję pierwszych sześć dokładnie przypisanych cytatów.");
  return out.append("\nTo potwierdza, co rzeczywiście pokazano z odczytu. Nie potwierdza automatycznie prawdziwości wszystkich wniosków ani aktualności. Nie pobierałem stron ponownie.").toString();
 }
}
