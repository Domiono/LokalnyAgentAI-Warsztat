package pl.localagent.ai;
import java.util.*;
import java.nio.file.*;
final class TestGroundedSource {
 static GroundedEvidence.Source actual(PublicWeb.Page page)throws Exception{
  org.json.JSONObject row=new org.json.JSONObject().put("kind","web").put("url",page.url).put("excerpts",new org.json.JSONArray(page.excerpts)).put("page_body_indexes069",PageEvidence.bodyIndexes(page));
  return new GroundedEvidence.Source(page.url,page.excerpts,PageEvidence.boundRows(row));
 }
 public static void main(String[] args)throws Exception{
  String product=new String(Files.readAllBytes(Paths.get("qa-fixtures/product.html")),java.nio.charset.StandardCharsets.UTF_8);
  String terms=new String(Files.readAllBytes(Paths.get("qa-fixtures/terms.html")),java.nio.charset.StandardCharsets.UTF_8);
  List<GroundedEvidence.Source> a=Arrays.asList(actual(PublicWeb.extractPage("https://example.org/terms",terms)),actual(PublicWeb.extractPage("https://example.org/product",product)));
  String q="Ile zapłacę za dobę z jedną porcją proszku, ile mam mieć z kaucją i czy dowozicie?";
  String r=GroundedMath.answer(GroundedEvidence.select(a,q,""),q,"");
  if(r==null||!r.contains("60 zł")||!r.contains("240 zł")||!r.contains("Brak dowozu"))throw new AssertionError(r);
  String f="a bez proszku?";String r2=GroundedMath.answer(GroundedEvidence.select(a,f,q),f,q);
  if(r2==null||!r2.contains("47 zł")||!r2.contains("227 zł"))throw new AssertionError(r2);
  if(GroundedMath.answer(GroundedEvidence.select(a,"a bez proszku przez 2 dni?",q),"a bez proszku przez 2 dni?",q)!=null)throw new AssertionError("ambiguous changed quantities");
  String g="Czy zejście do 75% na pewno usunie spadki FPS? Z rozdzielczości 1920x1080";
  List<GroundedEvidence.Source> gpu=Collections.singletonList(actual(PublicWeb.extractPage("https://example.org/render","<p>In scenes that are bottlenecked by the GPU (rather than by the CPU), decreasing the resolution scale can improve performance significantly.</p>")));
  String r3=GroundedMath.answer(GroundedEvidence.select(gpu,g,""),g,"");if(r3==null||!r3.contains("1440×810")||!r3.contains("43,75%")||!r3.contains("CPU"))throw new AssertionError(r3);
  if(!GroundedEvidence.safeAnswer("Test https://fake.example.net [S1]",gpu).contains("https://example.org/render"))throw new AssertionError("citation");
  System.out.println("PASS: synthetic evidence select, exact totals, changed-quantity refusal, resolution and app-verified citation.");
 }
}
