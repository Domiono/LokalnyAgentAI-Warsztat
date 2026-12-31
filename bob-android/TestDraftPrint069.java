package pl.localagent.ai;
import java.util.*;import org.json.*;
public final class TestDraftPrint069{
 public static void main(String[] args)throws Exception{
  String body="Dzien dobry & <script>test</script>.\n\nKoniec: tak.",title="Ogloszenie  & test";
  String doc=DraftPrint069.render(body,title);if(!TextWorkshop065.digest(doc).equals("aeafa7f9390e8852f834d6445e98bbfd044bdc1bd5b8b823d287f60419463626")||doc.contains("<script>"))throw new AssertionError("HTML parity");
  DraftPrint069.Request req=DraftPrint069.request("Przygotuj ten tekst do druku z tytułem \"Ogloszenie  & test\"");
  if(req==null||req.hold||!title.equals(req.title))throw new AssertionError("exact title");
  if(DraftPrint069.request("Przygotuj ten tekst do druku i wyślij")==null||!DraftPrint069.request("Przygotuj ten tekst do druku i wyślij").hold)throw new AssertionError("mixed");
  JSONObject writing=new JSONObject().put("kind","writing").put("draft_digest065",TextWorkshop065.digest(body)).put("draft_version065","0123456789abcdef0123456789abcdef");
  JSONArray history=new JSONArray().put(new JSONObject().put("role","assistant").put("content",body).put("anchor",writing));
  String raw="Przygotuj ten tekst do druku z tytułem \"Ogloszenie  & test\"";TextWorkshop065.Result prepared=DraftPrint069.prepare(history,writing,raw,req);
  history.put(new JSONObject().put("role","user").put("content",raw));
  if(!doc.equals(DraftPrint069.captured(history,prepared.anchor)))throw new AssertionError("exact history");
  prepared.anchor.getJSONObject(DraftPrint069.KEY).put("title","Inny").put("html_sha",TextWorkshop065.digest(DraftPrint069.render(body,"Inny")));
  if(DraftPrint069.captured(history,prepared.anchor)!=null)throw new AssertionError("tamper");
  System.out.println("PASS Android printable draft exact HTML parity, title, origin, tamper");
 }
}
