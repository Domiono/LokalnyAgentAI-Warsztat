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
 /** Recheck the retained matching turn and host-authenticated scope after restart. */
 static void verifyHistory(JSONArray history,Portable070.Auth auth,String project,String archive,JSONObject anchor,String graph)throws Exception{
  int matches=0;
  for(int i=history.length()-1;i>=1;i--){
   JSONObject row=history.optJSONObject(i),prior=history.optJSONObject(i-1);if(row==null||prior==null)continue;if(row.optBoolean("context_reset",false))break;
   if(!"assistant".equals(row.optString("role"))||!"user".equals(prior.optString("role"))||!archive.equals(row.optString("archive"))||row.optJSONObject("anchor")==null||!GoalContract068.canonical(anchor).equals(GoalContract068.canonical(row.getJSONObject("anchor"))))continue;
   Map<String,Object> m=auth.open(row.getString(KEY));
   if(!Portable070.keys(m,"project","request","archive","source","graph","nonce")||!project.equals(m.get("project"))||!prior.getString("content").equals(m.get("request"))||!archive.equals(m.get("archive"))||!anchor.getString("source_sha").equals(m.get("source"))||!graph.equals(m.get("graph")))throw new java.io.IOException();matches++;
  }
  if(matches!=1)throw new java.io.IOException();
 }
}
