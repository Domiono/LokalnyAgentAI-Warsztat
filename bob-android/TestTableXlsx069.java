package pl.localagent.ai;
import java.util.*;import java.util.zip.*;import java.io.*;import org.json.*;
public final class TestTableXlsx069{
 static byte[] sheet(TableXlsx069.Book b)throws Exception{
  try(ZipInputStream in=new ZipInputStream(new ByteArrayInputStream(b.bytes))){ZipEntry e;while((e=in.getNextEntry())!=null){ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] buf=new byte[4096];int n;while((n=in.read(buf))>=0)out.write(buf,0,n);if("xl/worksheets/sheet1.xml".equals(e.getName()))return out.toByteArray();}}
  throw new AssertionError("sheet missing");
 }
 public static void main(String[] args)throws Exception{
  String body="Kategoria;Kwota;Ilosc | A;12,5;2 | B;-4,25;3",precise="Kategoria;Kwota | -Kod;123456789012,12345678 | B;0,00000001";
  TableXlsx069.Book a=TableXlsx069.workbook(ChatTable065.table(body),true),b=TableXlsx069.workbook(ChatTable065.table(precise),true);
  if(!ArtifactPhoto.sha(sheet(a)).equals("a0a243020209b41bd9b934fdfc923622ccbf24cb3d5db72ccf5d4b14b393956a")||!ArtifactPhoto.sha(sheet(b)).equals("c400155e90b0fdd380c63908f29ec3c51465e0fd36ff9a35292109660e5d148b")||b.precision!=2)throw new AssertionError("XML precision parity");
  if(!Arrays.equals(a.bytes,TableXlsx069.workbook(ChatTable065.table(body),true).bytes))throw new AssertionError("deterministic bytes");
  boolean held=false;try{TableXlsx069.workbook(ChatTable065.table("Kategoria;Kwota | A;2 | Razem;2"),true);}catch(IllegalArgumentException e){held=TableXlsx069.TOTAL_HOLD.equals(e.getMessage());}if(!held)throw new AssertionError("duplicate total");
  if(!"totals".equals(TableXlsx069.request("Przygotuj te dane do Excela z sumami"))||!"hold".equals(TableXlsx069.request("Przygotuj te dane do Excela z sumami i wyślij"))||TableXlsx069.request("Zapisz tabelę nr 1 jako CSV")!=null)throw new AssertionError("scope");
  String importText="Dane do analizy: "+body,exportText="Przygotuj te dane do Excela z sumami";
  JSONObject marker=new JSONObject().put("kind","chat_table065").put("digest065",TextWorkshop065.digest(body));
  JSONArray h=new JSONArray().put(new JSONObject().put("role","user").put("content",importText)).put(new JSONObject().put("role","assistant").put("content","Tabela").put("anchor",marker));
  TextWorkshop065.Result prepared=TableXlsx069.prepare(h,marker,exportText,"totals");
  h.put(new JSONObject().put("role","user").put("content",exportText));
  if(!Arrays.equals(a.bytes,TableXlsx069.captured(h,prepared.anchor)))throw new AssertionError("captured proof");
  prepared.anchor.getJSONObject(TableXlsx069.KEY).put("totals",false);
  if(TableXlsx069.captured(h,prepared.anchor)!=null)throw new AssertionError("tamper");
  System.out.println("PASS Android real editable workbook XML precision and totals; deterministic local ZIP");
 }
}
