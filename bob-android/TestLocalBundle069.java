package pl.localagent.ai;
import java.util.*;import java.nio.charset.StandardCharsets;import org.json.*;
public final class TestLocalBundle069{
 public static void main(String[] args)throws Exception{
  String[] good={"Spakuj te sprawdzone pliki do ZIP","Spakuj te pliki","Zrób archiwum ZIP z Dane.csv i \"folder/Notatka ze spacja.txt\""};
  for(String q:good)if(LocalBundle069.request(q)==null||"hold".equals(LocalBundle069.request(q).mode))throw new AssertionError(q);
  for(String q:Arrays.asList("Spakuj te pliki i wyślij","Spakuj dane.csv i Dane.csv do ZIP","Spakuj ../Config.json do ZIP","Spakuj hasla.json do ZIP"))if(LocalBundle069.request(q)==null||!"hold".equals(LocalBundle069.request(q).mode))throw new AssertionError(q);
  String pbr="Spakuj mapy PBR AO ao.png roughness rough.png metallic metal.png";
  if(PbrPack057.request(pbr)==null||LocalBundle069.request(pbr)!=null)throw new AssertionError("existing ORM route");
  for(String tail:Arrays.asList(" i wyślij"," i usuń ao.png"," do ZIP"))if(PbrPack057.request(pbr+tail)!=null||LocalBundle069.request(pbr+tail)==null||!"hold".equals(LocalBundle069.request(pbr+tail).mode))throw new AssertionError("mixed PBR "+tail);
  if(!"paths".equals(LocalBundle069.request("Spakuj ao.png i rough.png i metal.png do ZIP").mode))throw new AssertionError("exact ZIP maps");
  String digest="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";
  LocalBundle069.Result r=LocalBundle069.pack(digest,digest,Arrays.asList("Dane.csv","folder/Notatka ze spacja.txt"),p->p.equals("Dane.csv")?"A,B\n1,2\n".getBytes(StandardCharsets.UTF_8):new byte[0]);
  if(!LocalBundle069.validArchive(r.bytes,r.anchor)||r.anchor.getJSONArray("entries").getJSONObject(1).getInt("size")!=0)throw new AssertionError("real archive");
  byte[] bad=r.bytes.clone();bad[30]^=1;if(LocalBundle069.validArchive(bad,r.anchor))throw new AssertionError("tamper");
  System.out.println("PASS Android real local ZIP exact scope and byte verifier");
 }
}
