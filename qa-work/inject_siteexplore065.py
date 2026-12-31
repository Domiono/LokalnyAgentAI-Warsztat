"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA SITEEXPLORE ONLY" not in s
stub=r'''
        // QA SITEEXPLORE ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobSiteExploreQA","search "+query);
            throw new java.io.IOException("Unexpected external search "+query);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA SITEEXPLORE ONLY" not in s
stub=r'''
        // QA SITEEXPLORE ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobSiteExploreQA","read "+address);
            String html;
            if(address.equals("https://example.com/")||address.equals("https://example.com"))html="<title>Synthetic QA</title><p>Strona główna serwisu z przykładową dokumentacją.</p><a href=\"/pomoc\">Pomoc</a> <a href=\"/instrukcja\">Instrukcja montażu</a> <a href=\"https://example.org/sekret\">Instrukcja montażu z innej domeny</a> <a href=\"/konto\">Konto</a>";
            else if(address.equals("https://example.com/instrukcja"))html="<title>Instrukcja montażu</title><p>W tej sekcji znajdziesz instrukcja montażu elementów testowych.</p><a href=\"/poradnik\">Instrukcja montażu poradnik</a>";
            else if(address.equals("https://example.com/pomoc"))html="<title>Pomoc</title><p>Ogólna pomoc przy korzystaniu z publicznego serwisu.</p><a href=\"/instrukcja\">Instrukcja montażu</a>";
            else if(address.equals("https://example.com/poradnik"))html="<title>Poradnik</title><p>Przykładowa instrukcja montażu pozwala sprawdzić sposób dołączania części.</p><a href=\"/\">Start</a>";
            else throw new java.io.IOException("Unexpected synthetic address "+address);
            return extractPage(address,html);
        }
'''
p.write_text(s.replace(needle,needle+stub))
