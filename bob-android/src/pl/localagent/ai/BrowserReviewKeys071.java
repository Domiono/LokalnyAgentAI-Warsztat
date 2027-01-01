package pl.localagent.ai;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import java.security.*;
import javax.crypto.*;
/** Nonexportable separate browser-review key, generated only on explicit opt-in. */
final class BrowserReviewKeys071 {
 static final String ALIAS="bob.browser.review071.v1";
 static synchronized Portable070.MacProvider explicitOpen()throws Exception{
  KeyStore store=KeyStore.getInstance("AndroidKeyStore");store.load(null);
  if(!store.containsAlias(ALIAS)){KeyGenerator g=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_HMAC_SHA256,"AndroidKeyStore");g.init(new KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_SIGN|KeyProperties.PURPOSE_VERIFY).setDigests(KeyProperties.DIGEST_SHA256).setKeySize(256).build());g.generateKey();}
  Key k=store.getKey(ALIAS,null);if(!(k instanceof SecretKey)||!"HmacSHA256".equalsIgnoreCase(k.getAlgorithm())||k.getEncoded()!=null)throw new KeyStoreException("Nonexportable browser key required");
  return bytes->{Mac m=Mac.getInstance("HmacSHA256");m.init(k);return m.doFinal(bytes);};
 }
}
