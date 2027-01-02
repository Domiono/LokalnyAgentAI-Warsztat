"""Disposable only. Lower exact fixture transport and one existing owner clock reference. No sensitive data."""
from pathlib import Path
import sys,os,runpy
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1';root=Path(sys.argv[1]);source=root/'bob-android/src/pl/localagent/ai';assert source.is_dir()
# Reuse actual proven revision transport with exact current scope checks.
old=Path(__file__).parent.parent/'revision071/inject_revision_ui071.py'
# Original injector reads sys.argv[1] and writes only the two lower Java classes.
runpy.run_path(str(old),run_name='__main__')
p=source/'PublicWeb.java';s=p.read_text();needle='if(!address.equals("https://talver.example.org/manual"))throw new IOException("QA holds unexpected source");';assert s.count(needle)==1
s=s.replace(needle,'if(!PinExpiryFixture072.allowed(address))throw new IOException("QA holds unexpected source");').replace('127.0.0.1",18711','127.0.0.1",18712')
needle='if(capture!=null)capture.accept(address,bytes,type,page);return page;';assert s.count(needle)==1
s=s.replace(needle,'if(capture==null)throw new IOException("QA expects explicit capture owner");PinExpiryFixture072.observed(address);capture.accept(address,bytes,type,page);return page;');p.write_text(s)
p=source/'MainActivity.java';s=p.read_text();needle='session->epoch==browserReviewEpoch071.get()&&!appHidden&&!closed,System::currentTimeMillis);';assert s.count(needle)==1
p.write_text(s.replace(needle,'session->epoch==browserReviewEpoch071.get()&&!appHidden&&!closed,PinExpiryFixture072::now);'))
p=source/'PinExpiryFixture072.java';assert not p.exists()
p.write_text('''package pl.localagent.ai;
import java.io.IOException;
/** QA only, exact ordered synthetic fixture timestamps. Real HMAC/TTL logic remains production. */
final class PinExpiryFixture072 {
 private static final String[] URLS={"https://docs.example.org/manual/guide.html","https://docs.example.org/manual/reference.html","https://other.example.org/guide.html","https://docs.example.org/manual/guide.html"};
 private static final long[] TIMES={1000L,301000L,301001L,602000L};
 private static int reads=0;private static long clock=1000L;
 static synchronized boolean allowed(String u){return reads<URLS.length&&URLS[reads].equals(u);}
 static synchronized void observed(String u)throws IOException{if(!allowed(u))throw new IOException("Unexpected fixture acquisition");clock=TIMES[reads++];}
 static synchronized long now(){return clock;}
}
''')
