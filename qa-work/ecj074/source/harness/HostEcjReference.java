package pl.bob.ecjqa;
import java.nio.file.*;
public final class HostEcjReference {
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[0]).toRealPath();
  EcjCore.Result bad=EcjCore.check(root,true);
  if(bad.compiled||bad.dex!=null||Files.exists(root.resolve("bad-out")))throw new AssertionError("bad output not discarded");
  System.out.println("BAD_REJECTED_PARTIAL_CLEANED");
  EcjCore.Result good=EcjCore.check(root,false);
  for(java.util.Map.Entry<String,String> e:good.classHashes.entrySet())System.out.println("class_sha "+e.getKey()+" "+e.getValue());
  System.out.println("DEX_SHA "+EcjCore.sha(good.dex)+" bytes="+good.dex.length);
  System.out.println("PASS ECJ fixed synthetic sources then D8; no SDK bootstrap; no generated code loaded");
 }
}
