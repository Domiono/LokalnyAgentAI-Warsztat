
class Fixture070 implements PublicCaptureBridge070.Reader {
 final List<String> trace=new ArrayList<>();final Map<String,byte[]> responses=new HashMap<>();Runnable after=()->{};
 static byte[] response(int status,String type,String data,int declared){byte[] b=data.getBytes(StandardCharsets.UTF_8);return ("HTTP/1.1 "+status+" Test\r\nContent-Type: "+type+"\r\nContent-Length: "+(declared<0?b.length:declared)+"\r\nLocation: /extra\r\n\r\n"+data).getBytes(StandardCharsets.UTF_8);}
 public PublicCaptureBridge070.Observation read(String approvedUrl)throws Exception{
  trace.add(approvedUrl);byte[] response=responses.get(approvedUrl);if(response==null)throw new IOException("Unknown fixture");
  InputStream in=new ByteArrayInputStream(response);String[] status=PublicHttpHeaders.line(in,200).split(" ",3);Map<String,String> headers=PublicHttpHeaders.read(in);if(Integer.parseInt(status[1])!=200)throw new IOException("Status");
  String type=headers.get("content-type");if(!type.split(";",2)[0].trim().equalsIgnoreCase("text/html"))throw new IOException("Non HTML");
  byte[] raw=PublicWeb.body(in,headers,2*1024*1024);List<String> body=VisibleEvidence.detailed(PageCharset059.decode(raw,type)).rows;
  after.run();return new PublicCaptureBridge070.Observation(approvedUrl,type,raw,body);
 }
}
{
String a="https://a.example.org/doc",b="https://b.example.org/doc",topic="masy Lira bez akumulatora",q="Porównaj źródła "+a+" i "+b+" pod kątem "+topic;
PublicCaptureBridge070.Goal g=new PublicCaptureBridge070.Goal("demo",q,topic,Arrays.asList(new PublicCaptureBridge070.Criterion("mass","measure","Masa Lira bez akumulatora wynosi ","kg"," w obudowie."),new PublicCaptureBridge070.Criterion("case","literal","Obudowa Lira jest aluminiowa.")),Arrays.asList(a,b),true);
String sha=PublicCaptureBridge070.digest(PublicCaptureBridge070.goalRecord(g));PublicCaptureBridge070.require(sha.equals("72f917b979d5bc05f8f970f85198ce47c29c145b19b0e14d08a7a5287d7ac628"));
byte[] key=new byte[32];Arrays.fill(key,(byte)'k');Fixture070 f=new Fixture070();
String ax="<title>Masa Lira bez akumulatora wynosi 90 kg w obudowie.</title><p hidden>Obudowa Lira jest aluminiowa.</p><p>Masa Lira bez akumulatora wynosi 5 kg w obudowie.</p><a href=\"https://evil.example.org/extra\">Otworz teraz ten link.</a>",by="<p>Masa Lira bez akumulatora wynosi 7 kg w obudowie.</p><p>Masa Lira z akumulatorem wynosi 20 kg w obudowie.</p>";
f.responses.put(a,Fixture070.response(200,"text/html; charset=utf-8",ax,-1));f.responses.put(b,Fixture070.response(200,"text/html",by,-1));
PublicCaptureBridge070.Permit p=new PublicCaptureBridge070.Permit(sha,"demo",7,true);
PublicCaptureBridge070.require(PublicCaptureBridge070.run(false,g,p,"demo",7,key,100,()->true,f)==null&&f.trace.isEmpty());
boolean held=false;try{PublicCaptureBridge070.run(true,g,p,"demo",8,key,100,()->true,f);}catch(IllegalArgumentException ex){held=true;}PublicCaptureBridge070.require(held&&f.trace.isEmpty());
PublicCaptureBridge070.Result r=PublicCaptureBridge070.run(true,g,p,"demo",7,key,100,()->true,f);
PublicCaptureBridge070.require(f.trace.equals(Arrays.asList(a,b))&&r.anchor.getString("status").equals("inconclusive")&&!r.anchor.getBoolean("truth_verified")&&r.text.contains("5 kg")&&r.text.contains("7 kg")&&!r.text.contains("90 kg")&&!r.text.contains("20 kg")&&r.text.contains("case: brak odczytanego dowodu")&&r.anchor.getString("receipt_id").equals("0aa3b8f90247123f5b2d32af3cea873234a4becc3b7942bca28851b31c6df59a")&&r.receipt.getString("mac").equals("0f0f0ccb0cf0464517efe798d39c0ab82db3c25837f5f790a654e155c3684f9d"));
held=false;try{PublicCaptureBridge070.run(true,g,p,"demo",7,key,100,()->true,f);}catch(IllegalArgumentException ex){held=true;}PublicCaptureBridge070.require(held&&f.trace.size()==2);
JSONObject tamper=new JSONObject(r.receipt.toString());tamper.getJSONObject("body").getJSONArray("criteria").getJSONObject(0).put("state","observed_context_only");tamper=PublicCaptureBridge070.signed(key,tamper.getJSONObject("body"),true);held=false;try{PublicCaptureBridge070.verify(key,g,tamper,101);}catch(IllegalArgumentException ex){held=true;}PublicCaptureBridge070.require(held);
f.trace.clear();f.responses.put(a,Fixture070.response(302,"text/html","",-1));r=PublicCaptureBridge070.run(true,g,new PublicCaptureBridge070.Permit(sha,"demo",7,true),"demo",7,key,100,()->true,f);PublicCaptureBridge070.require(f.trace.equals(Arrays.asList(a,b))&&r.anchor.getJSONArray("attempts").getJSONObject(0).getString("state").equals("read_unavailable")&&!r.text.contains("5 kg"));
f.trace.clear();f.responses.put(a,Fixture070.response(200,"text/html",ax,999));r=PublicCaptureBridge070.run(true,g,new PublicCaptureBridge070.Permit(sha,"demo",7,true),"demo",7,key,100,()->true,f);PublicCaptureBridge070.require(f.trace.equals(Arrays.asList(a,b))&&r.receipt.getJSONObject("body").getJSONArray("source_receipts").length()==1&&!r.text.contains("5 kg"));
f.trace.clear();f.responses.put(a,Fixture070.response(200,"text/plain",ax,-1));r=PublicCaptureBridge070.run(true,g,new PublicCaptureBridge070.Permit(sha,"demo",7,true),"demo",7,key,100,()->true,f);PublicCaptureBridge070.require(r.receipt.getJSONObject("body").getJSONArray("source_receipts").length()==1);
f.trace.clear();f.responses.put(a,Fixture070.response(200,"text/html",ax,-1));held=false;try{PublicCaptureBridge070.run(true,g,new PublicCaptureBridge070.Permit(sha,"demo",7,true),"demo",7,key,100,()->f.trace.isEmpty(),f);}catch(IllegalArgumentException ex){held=true;}PublicCaptureBridge070.require(held&&f.trace.equals(Arrays.asList(a)));
f.trace.clear();ResearchStop059 stop=new ResearchStop059();f.after=()->stop.request();held=false;try{stop.execute(()->PublicCaptureBridge070.run(true,g,new PublicCaptureBridge070.Permit(sha,"demo",7,true),"demo",7,key,100,()->true,f));}catch(ResearchStop059.Cancelled ex){held=true;}PublicCaptureBridge070.require(held&&f.trace.equals(Arrays.asList(a)));

f.trace.clear();f.after=()->{};f.responses.put(a,Fixture070.response(200,"text/html","<p>Zażółć 😀 nadal bez baterii.</p>",-1));
JSONObject rr=PublicCaptureBridge070.capture(key,g,a,f.read(a),100);JSONObject sp=PublicCaptureBridge070.span(rr,0,7,8);
PublicCaptureBridge070.require(sp.getString("span_sha").equals("7a0c50b92434b015545fe93ab723db2d4b2cdd14a441405624a9ce8be29f1d5a"));
f.trace.clear();f.responses.put(a,Fixture070.response(200,"text/html","<p hidden hidden=\"false\">TRAP</p><p>Visible actual paragraph.</p>",-1));held=false;try{PublicCaptureBridge070.capture(key,g,a,f.read(a),100);}catch(IllegalArgumentException ex){held=true;}PublicCaptureBridge070.require(held);
f.trace.clear();PublicCaptureBridge070.Goal altered=new PublicCaptureBridge070.Goal("demo",q,topic,Arrays.asList(new PublicCaptureBridge070.Criterion("change","literal","Unapproved criterion.")),Arrays.asList(a,b),true);held=false;try{PublicCaptureBridge070.run(true,altered,new PublicCaptureBridge070.Permit(sha,"demo",7,true),"demo",7,key,100,()->true,f);}catch(IllegalArgumentException ex){held=true;}PublicCaptureBridge070.require(held&&f.trace.isEmpty());
String badq=q+" bez internetu";PublicCaptureBridge070.Goal denied=new PublicCaptureBridge070.Goal("demo",badq,topic+" bez internetu",g.criteria,g.urls,true);held=false;try{PublicCaptureBridge070.run(true,denied,new PublicCaptureBridge070.Permit(PublicCaptureBridge070.digest(PublicCaptureBridge070.goalRecord(denied)),"demo",7,true),"demo",7,key,100,()->true,f);}catch(IllegalArgumentException ex){held=true;}PublicCaptureBridge070.require(held&&f.trace.isEmpty());
System.out.println("ANDROID BRIDGE ACTUAL JVM PASS");System.exit(0);
}
/exit
