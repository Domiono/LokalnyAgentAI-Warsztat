package pl.bob.artlibraryqa;
import com.android.tools.r8.*;
import com.android.tools.r8.origin.Origin;
import com.android.apksig.ApkVerifier;
import com.android.apksig.util.DataSources;
import java.nio.ByteBuffer;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
/** Fixed synthetic inputs only; no generated code loading, no VM/SDK stub in APK. */
public final class ProbeCore {
 public static String sha(byte[] b)throws Exception{StringBuilder out=new StringBuilder();for(byte v:MessageDigest.getInstance("SHA-256").digest(b))out.append(String.format(Locale.ROOT,"%02x",v&255));return out.toString();}
 public static byte[] dex(byte[] input)throws Exception{
  if(input.length<64||input.length>4096)throw new IllegalArgumentException("fixture");
  final byte[][] result={null};final boolean[] finished={false};
  D8Command cmd=D8Command.builder().addClassProgramData(input,Origin.unknown()).setMinApiLevel(35).setMode(CompilationMode.DEBUG).setProgramConsumer(new DexIndexedConsumer(){
   public void accept(int index,ByteDataView data,Set<String> descriptors,DiagnosticsHandler d){
    if(index!=0||result[0]!=null||data.getLength()>65536||!descriptors.equals(Collections.singleton("Lpl/bob/artfixture/Payload;")))throw new IllegalStateException("dex result");
    result[0]=data.copyByteData();
   }
   public void finished(DiagnosticsHandler d){finished[0]=true;}
  }).build();
  ExecutorService pool=Executors.newFixedThreadPool(2);
  try{D8.run(cmd,pool);}finally{pool.shutdownNow();}
  byte[] out=result[0];if(!finished[0]||out==null||out.length<112||out[0]!='d'||out[1]!='e'||out[2]!='x'||out[3]!=10)throw new IllegalStateException("dex header");
  return out;
 }
 public static String verify(byte[] apk)throws Exception{
  if(apk.length<1000||apk.length>131072)throw new IllegalArgumentException("fixture");
  ApkVerifier.Result r=new ApkVerifier.Builder(DataSources.asDataSource(ByteBuffer.wrap(apk))).setMinCheckedPlatformVersion(28).setMaxCheckedPlatformVersion(35).build().verify();
  if(!r.isVerified())return "REJECT";
  if(!r.isVerifiedUsingV3Scheme()||r.getSignerCertificates().size()!=1||!r.getAllErrors().isEmpty())throw new IllegalStateException("signature range");
  return sha(r.getSignerCertificates().get(0).getEncoded());
 }
}
