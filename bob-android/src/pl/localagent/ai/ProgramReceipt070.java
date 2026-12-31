package pl.localagent.ai;
import android.security.keystore.*;import java.security.*;import javax.crypto.*;import org.json.*;import java.nio.charset.StandardCharsets;import java.util.*;
final class ProgramReceipt070 {
 static final String ENABLED="program_pilot_opt_in070",EVER="program_pilot_ever070",ALIAS="bob.program.pilot070.v1",KEY="program_receipt070";
 static Portable070.Auth auth(boolean create)throws Exception{
  KeyStore ks=KeyStore.getInstance("AndroidKeyStore");ks.load(null);
  if(!ks.containsAlias(ALIAS)){if(!create)throw new KeyStoreException();KeyGenerator generator=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_HMAC_SHA256,"AndroidKeyStore");generator.init(new KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_SIGN|KeyProperties.PURPOSE_VERIFY).setDigests(KeyProperties.DIGEST_SHA256).setKeySize(256).build());generator.generateKey();}
  Key k=ks.getKey(ALIAS,null);if(!(k instanceof SecretKey)||k.getEncoded()!=null||!"HmacSHA256".equalsIgnoreCase(k.getAlgorithm()))throw new KeyStoreException();
  return new Portable070.Auth(data->{Mac m=Mac.getInstance("HmacSHA256");m.init(k);return m.doFinal(data);},"BobAI/program-pilot070/receipt/1\u0000");
 }
 static JSONObject marker(String project,String request,JSONObject anchor,String graph,String archive)throws Exception{return new JSONObject().put("project",project).put("request",request).put("archive",archive).put("source",anchor.getString("source_sha")).put("graph",graph).put("nonce",UUID.randomUUID().toString());}
}
