package pl.localagent.ai;
final class TestRetryAfter {
 public static void main(String[] args)throws Exception{
  if(PublicWeb.retryAfterSeconds("120",100)!=120)throw new AssertionError();
  if(PublicWeb.retryAfterSeconds("Thu, 01 Jan 1970 00:01:40 GMT",10)!=90)throw new AssertionError();
  if(PublicWeb.retryAfterSeconds("invalid",0)!=900)throw new AssertionError();
  boolean limited=false;try{PublicWeb.rateLimit("example.org","120");}catch(PublicWeb.RateLimit e){limited=true;}if(!limited)throw new AssertionError();
  limited=false;try{PublicWeb.checkCooldown("www.example.org");}catch(PublicWeb.RateLimit e){limited=true;}if(!limited)throw new AssertionError();
  PublicWeb.checkCooldown("example.net");System.out.println("PASS: Java Retry-After seconds/date/default and same-host cooldown");
 }
}
