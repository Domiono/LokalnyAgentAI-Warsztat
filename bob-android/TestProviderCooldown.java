package pl.localagent.ai;
final class TestProviderCooldown {
 public static void main(String[] args)throws Exception{
  try{PublicWeb.rateLimit("html.duckduckgo.com","120");throw new AssertionError();}catch(PublicWeb.RateLimit expected){}
  boolean a=false,b=false;try{PublicHtmlSearch.query("fotosynteza");}catch(PublicWeb.RateLimit e){a=true;}
  try{VisualWebFetch.get("https://html.duckduckgo.com/",new VisualWebPolicy.Budget(),true);}catch(PublicWeb.RateLimit e){b=true;}
  if(!a||!b)throw new AssertionError("Search and visual fetch must stop on the same host");
  PublicWeb.checkCooldown("pl.wikipedia.org");
  System.out.println("PASS: search and visual reader respect the same per-host cooldown before DNS/HTTP; independent provider remains available");
 }
}
