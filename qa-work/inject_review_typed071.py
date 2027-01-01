"""QA-only extra typed-field search fixtures atop prior exact browser injection.
Pass disposable PublicSearch.java and PublicWeb.java. No external I/O."""
import sys
from pathlib import Path
sp,wp=map(Path,sys.argv[1:]);s=sp.read_text();w=wp.read_text()
needle='static JSONObject general(String query)throws Exception{TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);'
assert s.count(needle)==1
addition='''
        if(!"wymagania tavren dotyczace pamieci i wersji".equals(query))throw new IOException("QA rejects unexpected search");
        android.util.Log.i("BobTyped071QA","SEARCH "+query);
        StringBuilder html=new StringBuilder();for(int i=1;i<=5;i++){String url="https://tavren-"+i+".example.org/docs";html.append("<a class='result__a' href='").append(url).append("'>Dokumentacja ").append(i).append("</a><a class='result__snippet' href='").append(url).append("'>777 MiB fake snippet</a>");}
        JSONArray resultRows=new JSONArray();for(String[] row:PublicHtmlSearch.parse(html.toString()))resultRows.put(new JSONObject().put("url",row[0]).put("label",row[1]).put("snippet",row[2]));
        if(typedQaReturn071())return new JSONObject().put("query",query).put("links",resultRows).put("provider","Publiczne wyniki DuckDuckGo (HTML, bez logowania)");
'''
sp.write_text(s.replace(needle,needle+addition).replace(needle,'private static boolean typedQaReturn071(){return true;}\n    '+needle,1))
needle='static Page readPage(String address,CaptureHtml070 capture)throws Exception{'
assert w.count(needle)==1
addition='''
        TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
        if(address.matches("https://tavren-[1-5]\\\\.example\\\\.org/docs")){
            android.util.Log.i("BobTyped071QA","GET "+address);
            String html=address.contains("tavren-4.")?"<main><p>Tavren pamiec: 64 MiB.</p><p hidden>Tavren pamiec: 900 MiB.</p></main>":address.contains("tavren-5.")?"<main><p>Tavren wersja: 2.4.0.</p></main>":"<main><p>Wymagania Tavren dotyczace pamieci i wersji omawiane sa ogolnie bez podanych konkretnych wartosci.</p></main>";
            byte[] raw=html.getBytes(java.nio.charset.StandardCharsets.UTF_8);Page page=extractDocument(address,raw,"text/html");if(capture!=null)capture.accept(address,raw,"text/html",page);return page;
        }
'''
# Prior browser injection rejects all nonfixture reads, so no escape after this branch.
wp.write_text(w.replace(needle,needle+addition))
