package pl.localagent.ai;
import java.util.*;
final class TestHistorySearch {
 public static void main(String[] args) {
  List<GroundedEvidence.Source> test=Arrays.asList(new GroundedEvidence.Source("https://example.org/a",Arrays.asList("Kaucja 180 zł","Cena za dobę 47 zł")),new GroundedEvidence.Source("https://example.net/b",Arrays.asList("Kaucja 250 zł")),new GroundedEvidence.Source("https://example.org/a",Arrays.asList("Kaucja 999 zł")),new GroundedEvidence.Source("http://example.org",Arrays.asList("Kaucja 777 zł")),new GroundedEvidence.Source("https://example.com/c",Arrays.asList("Godziny otwarcia 09:00")));
  String q=PageEvidence.historyCommand("Przeszukaj zapisane strony kaucja");
  if(!"kaucja".equals(q))throw new AssertionError(q);
  PageEvidence.HistoryResult r=PageEvidence.historySearch(test,q);
  if(r.sources.size()!=2||!r.text.contains("180 zł")||!r.text.contains("250 zł")||r.text.contains("999 zł")||r.text.contains("777 zł"))throw new AssertionError(r.text);
  if(!PageEvidence.historySearch(test,"kaucja mars").sources.isEmpty())throw new AssertionError("all terms required");
  if(!PageEvidence.historySearch(Collections.emptyList(),"kaucja").text.contains("Nie znalazłem"))throw new AssertionError("empty");
  if(PageEvidence.historyCommand("Nie przeszukuj zapisanych stron")!=null)throw new AssertionError("negated");
  if(!PageEvidence.external("history_search",r.text))throw new AssertionError("model isolation");
  System.out.println("PASS: saved-page retrieval, cross-origin rank, dedup, URL filter, all terms, empty, negation, model isolation");
 }
}
