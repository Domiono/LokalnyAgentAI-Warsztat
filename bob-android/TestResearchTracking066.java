package pl.localagent.ai;
import java.net.URLEncoder;
import java.util.*;
final class TestResearchTracking066{
 static void check(boolean yes,String description){if(!yes)throw new AssertionError(description);}
 static String a(String address)throws Exception{return "<a class='result__a' href='//duckduckgo.com/l/?uddg="+URLEncoder.encode(address,"UTF-8")+"&amp;rut=demo'>Synthetic QA</a>";}
 public static void main(String[] args)throws Exception{
  String base="https://example.org/article";
  List<String[]> rows=PublicHtmlSearch.parse(a(base+"?utm_source=abc&fbclid=SECRET_TRACKER#opis")+a(base+"?utm_source=other")+a("https://example.net/page?gclid=track"));
  check(rows.size()==2,"distinct canonical links");check(rows.get(0)[0].equals(base),"tracking and anchor removed");check(rows.get(1)[0].equals("https://example.net/page"),"second canonical source");
  for(String suffix:new String[]{"?utm_source=x&token=y","?utm_source=x&foo=y","?utm_source=x&utm_source=y","?utm_source=x#token=y","?utm_source=x#","?"}){
   boolean refused=false;try{PublicHtmlSearch.parse(a(base+suffix));}catch(Exception good){refused=true;}check(refused,"query refusal "+suffix);
  }
  for(String address:new String[]{"https://example.org/login?utm_source=x","https://127.0.0.1/?utm_source=x","https://user:pass@example.org/?utm_source=x","https://example.org/%2e%2e?utm_source=x"}){
   boolean refused=false;try{PublicHtmlSearch.parse(a(address));}catch(Exception good){refused=true;}check(refused,"unsafe destination refused");
  }
  System.out.println("PASS: Java actual parser, canonical tracking removal only, duplicate/unknown/credential query rejection.");
 }
}
