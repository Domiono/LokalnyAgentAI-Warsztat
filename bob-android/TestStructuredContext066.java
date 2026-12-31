package pl.localagent.ai;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import org.json.JSONObject;
import org.json.JSONArray;

public final class TestStructuredContext066 {
 static void need(boolean yes,String why){if(!yes)throw new AssertionError(why);}
 interface Attempt{void run()throws Exception;}
 static void fail(Attempt action,String message)throws Exception{
    try{action.run();throw new AssertionError("Unexpected success "+message);}
    catch(IOException e){need(e.getMessage().equals(message),e.toString());}
 }
 static JSONObject result(String reason)throws Exception{
    return new JSONObject().put("choices",new JSONArray().put(new JSONObject().put("finish_reason",reason).put("message",new JSONObject().put("content","{\"text\":\"value = 5\\n\"}"))));
 }
 public static void main(String[] args)throws Exception{
    String source="value = 1\n";JSONObject body=new JSONObject().put("messages",new JSONArray().put(new JSONObject().put("role","user").put("content",source))).put("max_tokens",1600).put("response_format",new JSONObject().put("type","json_object"));
    String original=body.toString();List<String> calls=new ArrayList<>();
    ContextWindow059.Counter exact=request->ContextWindow059.tokens(request,(path,payload)->{
      calls.add(path);
      if(path.equals("/apply-template")){
        need(payload.toString().equals(original),"structured original mutated");
        return new JSONObject().put("prompt","QA FULL "+source);
      }
      need(path.equals("/tokenize")&&payload.getString("content").equals("QA FULL "+source)&&payload.getBoolean("add_special")&&payload.getBoolean("parse_special"),"bad token request");
      JSONArray ids=new JSONArray();for(int i=0;i<1424;i++)ids.put(1);return new JSONObject().put("tokens",ids);
    });
    need(StructuredContext066.requested(body)&&!StructuredContext066.requested(new JSONObject()),"scope");
    fail(()->StructuredContext066.prepare(body,3072,r->1425),StructuredContext066.LIMIT);
    fail(()->StructuredContext066.prepare(body,3072,r->{throw new IOException("tokenizer offline");}),StructuredContext066.COUNT);
    fail(()->StructuredContext066.prepare(body,3072,r->-1),StructuredContext066.COUNT);
    StructuredContext066.prepare(body,3072,exact);
    need(calls.size()==2&&calls.get(0).equals("/apply-template")&&calls.get(1).equals("/tokenize"),"exact count not called");
    fail(()->StructuredContext066.verify(result("length")),StructuredContext066.INCOMPLETE);
    fail(()->StructuredContext066.verify(new JSONObject()),StructuredContext066.INCOMPLETE);
    JSONObject success=result("stop");need(StructuredContext066.verify(success)==success,"completed response changed");
    need(body.toString().equals(original),"request changed");
    System.out.println("PASS: actual Android JSONObject structured slot guard, full source unchanged, exact limit + tokenizer recovery, incomplete valid JSON rejected");
 }
}
