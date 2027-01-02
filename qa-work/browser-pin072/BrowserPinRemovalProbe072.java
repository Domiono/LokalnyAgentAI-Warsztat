package pl.localagent.ai;
import java.util.*;import java.util.concurrent.atomic.*;import java.net.*;import java.io.*;import java.nio.charset.StandardCharsets;import javax.crypto.Mac;import javax.crypto.spec.SecretKeySpec;import com.sun.net.httpserver.*;import org.json.*;
/** Actual localhost fixture, production parser/owner; no native UI claim. */
public class BrowserPinRemovalProbe072 {
 static final String A="https://docs.example.org/manual/guide.html",B="https://docs.example.org/manual/reference.html",C="https://other.example.org/guide.html";
 static void check(boolean b){if(!b)throw new AssertionError();}
 interface Op{void run()throws Exception;}
 static void hold(Op f)throws Exception{try{f.run();throw new AssertionError("Expected HOLD");}catch(IllegalArgumentException|IOException ok){}}
 static BrowserPanel.Entry open(NativeBrowserReview070 r,String url,NativeBrowserReview070.Reader reader)throws Exception{NativeBrowserReview070.Open p=r.prepareOpen(url,true);NativeBrowserReview070.Captured c=r.read(p,reader,true);r.acceptDisplayed(c,c.entry,true);return c.entry;}
 static JSONArray pin(NativeBrowserReview070 r,BrowserPanel.Entry e)throws Exception{JSONObject p=r.offerPin(e,true);return r.approvePin(p.getString("token"),p.getString("display_sha"),true);}
 static String id(JSONObject o)throws Exception{return o.getString("receipt_id");}
 static String dig(Object x)throws Exception{return GoalContract068.digest(x);}
 public static void main(String[] args)throws Exception{
  List<String> hits=Collections.synchronizedList(new ArrayList<>());AtomicLong now=new AtomicLong(1000);AtomicBoolean active=new AtomicBoolean(true);
  HttpServer server=HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(),0),0);server.createContext("/",x->{String name=x.getRequestHeaders().getFirst("X-Fixture-Source");hits.add(name);int n=name.equals(A)?(Collections.frequency(hits,A)==1?25:40):name.equals(B)?12:name.equals(C)?50:-1;if(n<0)throw new AssertionError("unexpected source");byte[] data=("<html><body><main><p>Masa obudowy Talver wynosi "+n+" kg w konfiguracji lokalnej.</p><p>Opis techniczny obejmuje konfigurację urządzenia testowego.</p><p hidden>Masa obudowy Talver wynosi 90 kg w konfiguracji lokalnej.</p></main></body></html>").getBytes(StandardCharsets.UTF_8);x.getResponseHeaders().set("Content-Type","text/html");x.sendResponseHeaders(200,data.length);try(OutputStream out=x.getResponseBody()){out.write(data);}});server.start();
  try{
   byte[] key=new byte[32];Arrays.fill(key,(byte)120);Portable070.MacProvider signer=data->{Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));return m.doFinal(data);};
   NativeBrowserReview070.Reader reader=(u,o)->{HttpURLConnection conn=(HttpURLConnection)new URL("http://127.0.0.1:"+server.getAddress().getPort()+"/").openConnection();conn.setRequestProperty("X-Fixture-Source",u);conn.setConnectTimeout(5000);conn.setReadTimeout(5000);conn.setInstanceFollowRedirects(false);byte[] raw;try(InputStream in=conn.getInputStream()){raw=in.readAllBytes();}finally{conn.disconnect();}PublicWeb.Page p=PublicWeb.extractDocument(u,raw,"text/html");o.accept(u,raw,"text/html",p);return p;};
   NativeBrowserReview070 r=new NativeBrowserReview070(true,signer,s->active.get(),now::get);
   JSONObject old=pin(r,open(r,A,reader)).getJSONObject(0);now.set(301000);JSONObject valid=pin(r,open(r,B,reader)).getJSONObject(1);JSONObject other=pin(r,open(r,C,reader)).getJSONObject(2);now.set(602000);BrowserPanel.Entry fresh=open(r,A,reader);
   check(r.pinned().length()==3&&!r.pinSelectable072(id(old))&&r.pinSelectable072(id(valid))&&r.pinSelectable072(id(other))&&!r.canPin(fresh));
   List<String> ids=Arrays.asList(id(valid),id(other));List<PublicCaptureBridge070.Criterion> criteria=Collections.singletonList(new PublicCaptureBridge070.Criterion("wartosc","measure","Masa obudowy Talver wynosi ","kg"," w konfiguracji lokalnej."));
   hold(()->r.offerCompare(Arrays.asList(id(old),id(valid)),"Porownaj mase.",criteria,true));
   JSONObject one=r.offerCompare(ids,"Porownaj mase.",criteria,true);hold(()->r.removePin072(id(old),false));hold(()->r.removePin072("wrong",true));
   NativeBrowserReview070 foreign=new NativeBrowserReview070(true,signer,s->true,now::get);hold(()->foreign.removePin072(id(old),true));foreign.close();
   try(TurnCeiling071.Scope scoped=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){
    check(!r.executeCompare(one.getString("token"),one.getString("plan_sha"),true).getJSONObject("body").getBoolean("network_attempted"));
    JSONObject next=r.offerCompare(ids,"Porownaj mase.",criteria,true);JSONArray after=r.removePin072(id(old),true);check(after.length()==2&&dig(after.getJSONObject(0)).equals(dig(valid))&&dig(after.getJSONObject(1)).equals(dig(other))&&r.canPin(fresh));
    hold(()->r.executeCompare(next.getString("token"),next.getString("plan_sha"),true));hold(()->r.removePin072(id(old),true));
    JSONObject newer=pin(r,fresh).getJSONObject(2);check(!id(newer).equals(id(old))&&r.pinSelectable072(id(newer))&&newer.getLong("captured_ms")>old.getLong("captured_ms")&&!r.canPin(fresh));hold(()->r.removePin072(id(old),true));
    JSONObject plan=r.offerCompare(Arrays.asList(id(newer),id(other)),"Porownaj mase.",criteria,true),result=r.executeCompare(plan.getString("token"),plan.getString("plan_sha"),true).getJSONObject("body");
    check(!result.getBoolean("network_attempted")&&!result.getBoolean("truth_verified")&&result.getJSONArray("criteria").getJSONObject(0).getJSONArray("evidence").getJSONObject(0).getString("context").contains("40 kg"));
   }
   active.set(false);hold(()->r.removePin072(id(valid),true));r.close();check(hits.equals(Arrays.asList(A,B,C,A)));System.out.println("PASS JVM actual loopback expired signed pin listed but not selectable, exact same-owner explicit removal only, foreign/stale/cancel held, unrelated pins preserved, stale plan invalidated, fresh observed capture repinned locally, total four GET. TRACE="+hits);
  }finally{server.stop(0);}
 }
}
