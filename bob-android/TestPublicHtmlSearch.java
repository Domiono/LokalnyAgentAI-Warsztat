package pl.localagent.ai;
import java.util.*;
import java.net.URLEncoder;
final class TestPublicHtmlSearch {
 static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}
 static String anchor(String cls,String url,String text)throws Exception{
  return "<a class='"+cls+"' href='//duckduckgo.com/l/?uddg="+URLEncoder.encode(url,"UTF-8")+"&amp;rut=demo'>"+text+"</a>";
 }
 public static void main(String[] args)throws Exception{
  String good="https://example.org/docs";
  String h=anchor("result__a",good,"Example <b>guide</b> &amp; notes")+anchor("result__snippet",good,"Public excerpt for example")+anchor("result__a",good,"duplicate")+
   anchor("result__a","https://127.0.0.1/admin","private")+anchor("result__a","https://user:pass@example.org/","credentials")+anchor("result__a","https://example.org/login","login")+
   anchor("result__a","https://example.org/?token=secret","query")+anchor("result__a","https://example.org/%2e%2e","escape")+
   anchor("result__a result__a--ad","https://example.org/ad","ad")+anchor("result__a","https://example.com/public","Other")+
   "<a href='https://invalid.org/' class='navigation'>menu</a>";
  List<String[]> rows=PublicHtmlSearch.parse(h);check(rows.size()==2,"valid distinct results");check(rows.get(0)[0].equals(good),"normal redirect decoded");check(rows.get(0)[1].equals("Example guide & notes"),"text");check(rows.get(0)[2].equals("Public excerpt for example"),"snippet paired");
  for(String blocked:new String[]{"<form id='challenge-form'>Verify</form>"+h,"<div class='anomaly-modal'>Challenge</div>","<a class='result__a' href='javascript:alert(1)'>No</a>","<a class='result__a' href='//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org&uddg=https%3A%2F%2Fexample.net'>duplicate target</a>"}){
   boolean refused=false;try{PublicHtmlSearch.parse(blocked);}catch(Exception e){refused=true;}check(refused,"reject challenge/invalid");
  }
  check(PublicHtmlSearch.parse(anchor("result__a","https://example.org/captcha","CAPTCHA documentation")).size()==1,"keyword not a real challenge");
  String many="";for(int i=0;i<15;i++)many+=anchor("result__a","https://example.org/x"+i,"Result "+i);check(PublicHtmlSearch.parse(many).size()==5,"bound");
  check(PublicSearchPolicy.fallbackScope("Godot documentation").equals("github")&&PublicSearchPolicy.fallbackScope("Kraków historia").equals("wiki"),"limited source choice");
  System.out.println("PASS: direct public URLs, snippets, deduplication, ads, private URL and challenge rejection; bounded five results.");
  if(args.length>0&&args[0].equals("live")){
   try{
    List<String[]> found=PublicHtmlSearch.query("Godot documentation");
    check(found.size()>0,"live results");
    for(String[] row:found)System.out.println("PUBLIC_RESULT "+row[0]+" "+row[1]);
    System.out.println("PASS actual public search results: "+found.size());
   }catch(Exception e){System.out.println("LIVE_GENERAL_SEARCH_UNAVAILABLE: "+e.getMessage());System.exit(4);}
  }
 }
}
