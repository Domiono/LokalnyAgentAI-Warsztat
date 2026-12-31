package pl.localagent.ai;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import java.security.*;
import javax.crypto.*;
/** Native host key handles. No export; no implicit regeneration. Compile-only HOLD. */
final class PilotKeys070 {
 static final String PILOT="bob.read.pilot.auth070.v1",BANK="bob.experience.bank070.v1";
 static final String LIVE_DOMAIN="BobAI/read-pilot070/1\u0000",RUN_DOMAIN="BobAI/read-pilot-run070/1\u0000";
 private static KeyStore ks()throws Exception{KeyStore k=KeyStore.getInstance("AndroidKeyStore");k.load(null);return k;}
 // allowNew must come only from explicit initial opt-in with no retained scope.
 static synchronized Portable070.Auth live(boolean allowNew)throws Exception{return new Portable070.Auth(open(PILOT,allowNew),LIVE_DOMAIN);}
 static synchronized Portable070.Auth run(boolean allowNew)throws Exception{return new Portable070.Auth(open(PILOT,allowNew),RUN_DOMAIN);}
 static synchronized boolean exists(String alias)throws Exception{return ks().containsAlias(alias);}
 static synchronized void createBank()throws Exception{if(exists(BANK))throw new KeyStoreException("existing bank key");open(BANK,true);}
 static synchronized void eraseBank()throws Exception{KeyStore k=ks();if(k.containsAlias(BANK))k.deleteEntry(BANK);if(ks().containsAlias(BANK))throw new KeyStoreException("bank key removal failed");}
 static synchronized Portable070.MacProvider bank()throws Exception{return open(BANK,false);}
 private static Portable070.MacProvider open(String alias,boolean allowNew)throws Exception{
  KeyStore k=ks();if(!k.containsAlias(alias)){
   if(!allowNew)throw new KeyStoreException("protected key absent");
   KeyGenerator g=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_HMAC_SHA256,"AndroidKeyStore");
   g.init(new KeyGenParameterSpec.Builder(alias,KeyProperties.PURPOSE_SIGN|KeyProperties.PURPOSE_VERIFY).setDigests(KeyProperties.DIGEST_SHA256).setKeySize(256).build());g.generateKey();
  }
  Key key=ks().getKey(alias,null);if(!(key instanceof SecretKey)||!"HmacSHA256".equalsIgnoreCase(key.getAlgorithm())||key.getEncoded()!=null)throw new KeyStoreException("nonexportable HMAC required");
  return data->{Mac m=Mac.getInstance("HmacSHA256");m.init(key);return m.doFinal(data);};
 }
}
