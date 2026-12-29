package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
/** One verified main document. The WebView is never given a data: navigation. */
final class VisualPageCache {
 final String url;private final byte[] body;
 VisualPageCache(String address,String html)throws Exception {
  url=VisualWebPolicy.validate(address).toString();body=html.getBytes(StandardCharsets.UTF_8);
  if(body.length>VisualWebFetch.RESOURCE_CAP+4096)throw new java.io.IOException("Za duży dokument.");
 }
 byte[] forMainRequest(String address,boolean mainFrame,String method){
  if(!mainFrame||!"GET".equals(method))return null;
  try {return url.equals(VisualWebPolicy.validate(address).toString())?body.clone():null;}catch(Exception e){return null;}
 }
}
