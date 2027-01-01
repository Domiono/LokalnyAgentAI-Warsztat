"""QA only: replace final TLS connector with exact loopback fixture; retained parse and scope."""
import pathlib,sys
p=pathlib.Path(sys.argv[1]);s=p.read_text();start=s.index(' static String fetch(String scope,String input)throws Exception{');assert s.endswith('\n}\n');head=s[:start];p.write_text(head+''' static String fetch(String scope,String input)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);Endpoint e=endpoint(scope,input);PublicWeb.checkCooldown(e.host);ResearchStop059.check();
  return ProviderFallbackProbe071.capture(e);
 }
}
''')
