package pl.bob.artlibraryqa;
import java.nio.file.*;
public final class HostReference {
 public static void main(String[] args)throws Exception{
  byte[] payload=Files.readAllBytes(Paths.get(args[0])),apk=Files.readAllBytes(Paths.get(args[1])),tampered=Files.readAllBytes(Paths.get(args[2]));
  System.out.println("input_sha="+ProbeCore.sha(payload));byte[] dex=ProbeCore.dex(payload);System.out.println("dex_sha="+ProbeCore.sha(dex));System.out.println("dex_bytes="+dex.length);
  System.out.println("fixture_sha="+ProbeCore.sha(apk));System.out.println("cert_sha="+ProbeCore.verify(apk));System.out.println("tampered_sha="+ProbeCore.sha(tampered));if(!"REJECT".equals(ProbeCore.verify(tampered)))throw new AssertionError("tamper accepted");System.out.println("tamper=REJECT");
 }
}
