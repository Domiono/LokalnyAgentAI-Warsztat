package pl.localagent.ai;

import android.content.Context;
import android.content.SharedPreferences;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import java.security.KeyStore;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

/** Only the dedicated workshop can be remembered. Android Keystore encrypts its token
 * locally; the installer and source contain no credentials. */
final class WorkshopSetup {
    static final String OWNER="Domiono", REPO="LokalnyAgentAI-Warsztat", KEY=OWNER+"/"+REPO;
    static final String URL="https://github.com/settings/personal-access-tokens/new?name=LokalnyAgentAI&description=Warsztat+AI&target_name=Domiono&expires_in=90&contents=write&actions=write&pull_requests=write";
    private static final String ALIAS="LocalAgentAI.workshop.v1";
    private final SharedPreferences store;
    WorkshopSetup(Context c){store=c.getSharedPreferences("workshop_key",Context.MODE_PRIVATE);}
    static boolean matches(String owner,String repo){return KEY.equalsIgnoreCase(owner+"/"+repo);}
    static boolean valid(String t){return t!=null&&t.startsWith("github_pat_")&&t.length()<=300&&!t.matches(".*\\s.*");}
    static boolean publicStatus(){try{
        JSONObject data=GitHubControl.Http.publicWorkshop().call("GET","/repos/"+KEY,null);
        return KEY.equalsIgnoreCase(data.optString("full_name"))&&!data.optBoolean("private",true);
    }catch(Exception e){return false;}}
    private KeyStore ks()throws Exception{KeyStore k=KeyStore.getInstance("AndroidKeyStore");k.load(null);return k;}
    private SecretKey key(boolean create)throws Exception{
        KeyStore k=ks();if(k.containsAlias(ALIAS))return (SecretKey)k.getKey(ALIAS,null);
        if(!create)return null;
        KeyGenerator g=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES,"AndroidKeyStore");
        g.init(new KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_ENCRYPT|KeyProperties.PURPOSE_DECRYPT).setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).setKeySize(256).build());
        return g.generateKey();
    }
    boolean save(String token)throws Exception{
        if(!valid(token))throw new IllegalArgumentException("Nieprawidłowy klucz.");
        Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.ENCRYPT_MODE,key(true));c.updateAAD(KEY.getBytes(StandardCharsets.UTF_8));
        byte[] ciphertext=c.doFinal(token.getBytes(StandardCharsets.UTF_8));
        return store.edit().putString("iv",Base64.encodeToString(c.getIV(),Base64.NO_WRAP)).putString("ciphertext",Base64.encodeToString(ciphertext,Base64.NO_WRAP)).commit();
    }
    String load(){
        try{
            String ct=store.getString("ciphertext",""),iv=store.getString("iv","");
            if(ct.isEmpty()||ct.length()>1024||iv.length()>64)return null;
            SecretKey k=key(false);if(k==null)return null;
            Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.DECRYPT_MODE,k,new GCMParameterSpec(128,Base64.decode(iv,Base64.NO_WRAP)));c.updateAAD(KEY.getBytes(StandardCharsets.UTF_8));
            String t=new String(c.doFinal(Base64.decode(ct,Base64.NO_WRAP)),StandardCharsets.UTF_8);return valid(t)?t:null;
        }catch(Exception e){return null;}
    }
    void clear()throws Exception{store.edit().clear().commit();KeyStore k=ks();if(k.containsAlias(ALIAS))k.deleteEntry(ALIAS);}
}
