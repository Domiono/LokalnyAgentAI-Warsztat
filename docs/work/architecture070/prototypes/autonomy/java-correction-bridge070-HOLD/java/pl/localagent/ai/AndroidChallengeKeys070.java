package pl.localagent.ai;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import java.security.*;
import javax.crypto.*;
/** Host-only separate AndroidKeyStore handles, compile-only HOLD. */
final class AndroidChallengeKeys070{
 static synchronized Portable070.Auth live(boolean create)throws Exception{return open("bob.live.goal.auth070.v1",Challenge070.LIVE_DOMAIN,create);}
 static synchronized Portable070.Auth challenge(boolean create)throws Exception{return open("bob.live.challenge.auth070.v1",Challenge070.CH_DOMAIN,create);}
 private static Portable070.Auth open(String alias,String domain,boolean create)throws Exception{
  KeyStore ks=KeyStore.getInstance("AndroidKeyStore");ks.load(null);
  if(!ks.containsAlias(alias)){if(!create)throw new KeyStoreException("missing protected key");KeyGenerator g=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_HMAC_SHA256,"AndroidKeyStore");g.init(new KeyGenParameterSpec.Builder(alias,KeyProperties.PURPOSE_SIGN|KeyProperties.PURPOSE_VERIFY).setDigests(KeyProperties.DIGEST_SHA256).setKeySize(256).build());g.generateKey();}
  Key k=ks.getKey(alias,null);if(!(k instanceof SecretKey)||!"HmacSHA256".equalsIgnoreCase(k.getAlgorithm()))throw new KeyStoreException("wrong key");
  return new Portable070.Auth(data->{Mac mac=Mac.getInstance("HmacSHA256");mac.init(k);return mac.doFinal(data);},domain);
 }
}
