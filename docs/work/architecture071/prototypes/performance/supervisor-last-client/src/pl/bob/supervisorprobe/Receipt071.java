package pl.bob.supervisorprobe;
import android.content.Context;
import android.util.AtomicFile;
import android.util.Base64;
import org.json.JSONObject;
import java.io.*;
import java.security.*;
import java.security.spec.ECGenParameterSpec;
import java.nio.charset.StandardCharsets;
/** Fixed private records. Ephemeral signature binds the final exact bytes to the ready generation. */
final class Receipt071 {
 final KeyPair key;final String nonce;
 Receipt071()throws Exception{
  KeyPairGenerator gen=KeyPairGenerator.getInstance("EC");gen.initialize(new ECGenParameterSpec("secp256r1"));key=gen.generateKeyPair();
  byte[] n=new byte[32];new SecureRandom().nextBytes(n);nonce=Base64.encodeToString(n,Base64.NO_WRAP);
 }
 String seal(JSONObject payload)throws Exception{
  byte[] raw=payload.toString().getBytes(StandardCharsets.UTF_8);Owned.need(raw.length<=16384,"receipt bound");
  Signature sig=Signature.getInstance("SHA256withECDSA");sig.initSign(key.getPrivate());sig.update(raw);
  return new JSONObject().put("payload",Base64.encodeToString(raw,Base64.NO_WRAP)).put("signature",Base64.encodeToString(sig.sign(),Base64.NO_WRAP)).put("public",Base64.encodeToString(key.getPublic().getEncoded(),Base64.NO_WRAP)).toString();
 }
 static void write(Context c,String fixed,String text)throws Exception{
  Owned.need(fixed.equals("last-ready071.json")||fixed.equals("last-final071.json"),"receipt name");
  byte[] raw=text.getBytes(StandardCharsets.UTF_8);Owned.need(raw.length<=32768,"record bound");
  AtomicFile af=new AtomicFile(new File(c.getFilesDir(),fixed));FileOutputStream stream=af.startWrite();
  try{stream.write(raw);stream.getFD().sync();af.finishWrite(stream);}catch(Exception e){af.failWrite(stream);throw e;}
  try(FileInputStream in=af.openRead()){ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[1024];int n;while((n=in.read(b))!=-1){Owned.need(out.size()+n<=32768,"record read bound");out.write(b,0,n);}Owned.need(java.util.Arrays.equals(raw,out.toByteArray()),"exact durable readback");}
 }
}
