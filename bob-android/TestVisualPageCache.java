package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
public final class TestVisualPageCache{
 public static void main(String[] args)throws Exception{
  VisualPageCache p=new VisualPageCache("https://example.org/","<html><title>Example Domain</title></html>");
  byte[] main=p.forMainRequest("https://example.org/",true,"GET");if(main==null||!new String(main,StandardCharsets.UTF_8).contains("Example Domain"))throw new AssertionError("main page");
  main[0]=0;if(p.forMainRequest("https://example.org/",true,"GET")[0]!='<')throw new AssertionError("cache mutable");
  for(String wrong:new String[]{"https://example.org/other","https://other.org/","data:text/html;base64,abc","http://example.org/","https://127.0.0.1/"})if(p.forMainRequest(wrong,true,"GET")!=null)throw new AssertionError(wrong);
  if(p.forMainRequest(p.url,false,"GET")!=null||p.forMainRequest(p.url,true,"POST")!=null)throw new AssertionError("request scope");
  System.out.println("PASS exact validated cached main document, no data navigation, no cross-address or POST response.");
 }
}
