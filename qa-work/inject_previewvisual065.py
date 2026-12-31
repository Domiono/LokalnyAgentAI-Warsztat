"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA PREVIEWVISUAL ONLY" not in s
stub=r'''
        // QA PREVIEWVISUAL ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobPreviewVisualQA","search "+query);
            String[] urls;
            if(query.equals("Silnik Theta cienie dynamiczne"))urls=new String[]{"https://example.com/a1","https://example.org/a2"};
            else if(query.equals("Silnik Theta animacje szkieletowe"))urls=new String[]{"https://example.net/b1","https://example.edu/b2"};
            else if(query.equals("Silnik Theta eksport terenu"))urls=new String[]{"https://example.io/c1","https://example.co/c2"};
            else throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","SECRET_SNIPPET Silnik Alfa eksport terenu"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA PREVIEWVISUAL ONLY" not in s
stub=r'''
        // QA PREVIEWVISUAL ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobPreviewVisualQA","read "+address);
            String html;
            if(address.equals("https://example.com/a1"))html="<title>Odczyt 1</title><p>Silnik Theta cienie dynamiczne to przykładowe zagadnienie z publicznej dokumentacji testowej.</p>";
            else if(address.equals("https://example.org/a2"))html="<title>Odczyt 2</title><p>Silnik Theta cienie dynamiczne to przykładowe zagadnienie z publicznej dokumentacji testowej.</p>";
            else if(address.equals("https://example.net/b1"))html="<title>Odczyt 3</title><p>Silnik Theta animacje szkieletowe to przykładowe zagadnienie z publicznej dokumentacji testowej.</p>";
            else if(address.equals("https://example.edu/b2"))html="<title>Odczyt 4</title><p>Silnik Theta animacje szkieletowe to przykładowe zagadnienie z publicznej dokumentacji testowej.</p>";
            else if(address.equals("https://example.io/c1"))html="<title>Odczyt 5</title><p>Silnik Theta eksport terenu to przykładowe zagadnienie z publicznej dokumentacji testowej.</p>";
            else if(address.equals("https://example.co/c2"))html="<title>Odczyt 6</title><p>Silnik Theta eksport terenu to przykładowe zagadnienie z publicznej dokumentacji testowej.</p>";
            else throw new java.io.IOException("Unexpected synthetic address "+address);
            return extractPage(address,html);
        }
'''
p.write_text(s.replace(needle,needle+stub))

p=root/"VisualWebFetch.java";s=p.read_text();needle=" static Result get(String address,VisualWebPolicy.Budget budget,boolean page,String requiredHost)throws Exception {"
assert s.count(needle)==1 and "QA PREVIEWVISUAL ONLY" not in s
stub=r'''
  // QA PREVIEWVISUAL ONLY
  if(System.nanoTime()!=0){
   android.util.Log.i("BobPreviewVisualQA","visual "+address);
   if(page&&address.equals("https://example.com/a1"))return new Result(address,"text/html","<h1>Synthetic actual source</h1>".getBytes(java.nio.charset.StandardCharsets.UTF_8));
   throw new IOException("Unexpected synthetic visual resource");
  }
'''
p.write_text(s.replace(needle,needle+stub))
