"""QA-only: exact synthetic public main-body bytes; prevent all out-of-scope GETs."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text();needle='static Page readPage(String address,CaptureHtml070 capture)throws Exception{'
assert s.count(needle)==1
payload='''
        TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
        if(browserReviewQa071(address)){
            android.util.Log.i("BobBrowser071QA","GET "+address);
            StringBuilder intro=new StringBuilder();for(int i=0;i<380;i++)intro.append("<p>Separate introduction ").append(i).append(".</p>");
            String html;
            if(address.equals("https://docs.example.org/manual/guide.html"))html="<html><body><main><p>Masa Noro wynosi 5 kg w obudowie.</p>"+intro+"<p>Detailed <a href='#DrawBand'>DrawBand reference</a> is available below.</p><p>Read <a href='reference.html#LayerDock'>LayerDock reference</a> for further parameters.</p><p hidden>Do <a href='reference.html#hidden'>hidden reference</a>.</p><nav><a href='reference.html#nav'>Navigation</a></nav><p>Foreign <a href='https://evil.example.org/a.html#Tools'>external reference</a>.</p><section id='DrawBand'><h2>DrawBand</h2><p>DrawBand uses a local contour.</p></section></main></body></html>";
            else if(address.equals("https://docs.example.org/manual/reference.html"))html="<html><body><main>"+intro+"<dl><dt id='LayerDock'>LayerDock</dt><dd><p>LayerDock handles a bounded buffer.</p><p hidden>Never observed.</p></dd></dl></main></body></html>";
            else html="<html><body><main><p>Masa Noro wynosi 7 kg w obudowie.</p><p hidden>Masa Noro wynosi 90 kg w obudowie.</p></main></body></html>";
            byte[] raw=html.getBytes(java.nio.charset.StandardCharsets.UTF_8);Page page=extractDocument(address,raw,"text/html");if(capture!=null)capture.accept(address,raw,"text/html",page);return page;
        }
        if(browserReviewQaReject071())throw new IOException("QA holds unexpected URL");
'''
s=s.replace(needle,needle+payload).replace(needle,'private static boolean browserReviewQa071(String a){return "https://docs.example.org/manual/guide.html".equals(a)||"https://docs.example.org/manual/reference.html".equals(a)||"https://other.example.org/guide.html".equals(a);}\n    private static boolean browserReviewQaReject071(){return true;}\n    '+needle,1);p.write_text(s)
