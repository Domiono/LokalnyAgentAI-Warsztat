
package pl.localagent.ai;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import java.security.*;
import javax.crypto.*;
/** Separate app-private, nonexportable key; no local-runner key reuse. */
final class PublicPilotKeys070 {
 static final String ALIAS="bob.public.capture070.v1";
 private static KeyStore ks()throws Exception{KeyStore k=KeyStore.getInstance("AndroidKeyStore");k.load(null);return k;}
 // allowNew only at explicit initial host opt-in with no retained checkpoint.
 static synchronized Portable070.MacProvider open(boolean allowNew)throws Exception{
  KeyStore k=ks();
  if(!k.containsAlias(ALIAS)){
   if(!allowNew)throw new KeyStoreException("Public capture key absent");
   KeyGenerator g=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_HMAC_SHA256,"AndroidKeyStore");
   g.init(new KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_SIGN|KeyProperties.PURPOSE_VERIFY).setDigests(KeyProperties.DIGEST_SHA256).setKeySize(256).build());g.generateKey();
  }
  Key key=ks().getKey(ALIAS,null);
  if(!(key instanceof SecretKey)||!"HmacSHA256".equalsIgnoreCase(key.getAlgorithm())||key.getEncoded()!=null)throw new KeyStoreException("Nonexportable HMAC required");
  return data->{Mac m=Mac.getInstance("HmacSHA256");m.init(key);return m.doFinal(data);};
 }
}
