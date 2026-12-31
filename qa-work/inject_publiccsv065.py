"""Inject only a synthetic public CSV response into disposable Android UI QA."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA PUBLICCSV ONLY" not in s
stub=r'''
        // QA PUBLICCSV ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobPublicCsvQA","read "+address);
            if(!address.equals("https://example.com/data.csv"))throw new java.io.IOException("Unexpected synthetic address");
            byte[] raw="Nazwa;Ilosc;Opis\r\nA;2;\"tekst, element\"\r\nB;3;\"=1+1\"\r\n".getBytes(java.nio.charset.StandardCharsets.UTF_8);
            return extractDocument(address,raw,"text/csv; charset=utf-8");
        }
'''
p.write_text(s.replace(needle,needle+stub))
