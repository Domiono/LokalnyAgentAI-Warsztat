package pl.localagent.ai;

import java.io.*;
import java.net.SocketTimeoutException;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Stream interruption and HTTP framing tests without network access. */
public final class TestReadBody059 {
    static final String PAGE="<p>Program wymaga co najmniej 4 GB wolnej pamięci RAM.</p>";
    static final int SIZE=PAGE.getBytes(StandardCharsets.UTF_8).length;
    static final String LENGTH="Content-Length: "+SIZE;
    static final String CHUNKS="Transfer-Encoding: chunked";
    static final String CHUNK=Integer.toHexString(SIZE)+";format=html\r\n"+PAGE+"\r\n";

    static String read(String headers,String body,int cap)throws IOException {
        String raw="Content-Type: text/html; charset=UTF-8\r\n"+
            headers+(headers.isEmpty()?"":"\r\n")+"\r\n"+body;
        InputStream input=new ByteArrayInputStream(raw.getBytes(StandardCharsets.UTF_8));
        InputStream bounded=PublicWeb.bounded(input,System.nanoTime()+5_000_000_000L);
        Map<String,String> fields=PublicHttpHeaders.read(bounded);
        return new String(PublicWeb.body(bounded,fields,cap),StandardCharsets.UTF_8);
    }

    static void denied(String headers,String body,int cap)throws IOException {
        try {
            read(headers,body,cap);
            throw new AssertionError("Incomplete or ambiguous document accepted");
        } catch(IOException expected) { }
    }

    static void reportIssue()throws Exception {
        String hidden="example secret detail";
        for(Exception issue:Arrays.asList(new PublicWeb.HttpError(403),new java.net.UnknownHostException(hidden),
                new SocketTimeoutException(hidden),new javax.net.ssl.SSLHandshakeException(hidden),
                new EOFException(hidden),new java.net.ConnectException(hidden),new PublicHttpHeaders.Invalid(hidden),
                new IOException(hidden),new IllegalArgumentException(hidden))) {
            if(PublicWeb.issue(issue).contains(hidden))throw new AssertionError("exposed diagnostics");
        }
        String unavailable="https://example.org/a",ok="https://example.net/b";
        org.json.JSONArray links=new org.json.JSONArray();
        for(String url:Arrays.asList(unavailable,ok))links.put(new org.json.JSONObject().put("url",url));
        List<String> comments=new ArrayList<>(),previews=new ArrayList<>();
        PublicResearch.Result outcome=PublicResearch.readResults("program RAM","program RAM",
            new org.json.JSONObject().put("links",links),comments::add,(u,t,b)->previews.add(u),
            Collections.emptySet(),url->{
                if(url.equals(unavailable))throw new PublicWeb.HttpError(403);
                return PublicWeb.extractPage(url,PAGE);
            });
        String expected="Nie odczytałem example.org (HTTP 403).";
        if(!outcome.text.contains(expected)||!comments.contains(expected)||outcome.text.contains(unavailable)
                ||outcome.links.length()!=1||!ok.equals(outcome.links.getString(0))
                ||!previews.equals(Arrays.asList(ok)))throw new AssertionError("unverified domain in response");
    }

    public static void main(String[] args)throws Exception {
        reportIssue();
        for(String[] frame:new String[][]{
            {LENGTH,PAGE},{"",PAGE},{CHUNKS,CHUNK+"0\r\n\r\n"},
            {CHUNKS,CHUNK+"0\r\nX-Trace: done\r\n\r\n"}
        }) {
            if(!PAGE.equals(read(frame[0],frame[1],SIZE)))throw new AssertionError("missing text");
            denied(frame[0],frame[1],SIZE-1);
        }
        for(String header:new String[]{
            "Content-Length: 500",LENGTH+"\r\n"+LENGTH,"Content-Length: +"+SIZE,
            "Content-Length: -1","Content-Length: invalid","Content-Length: 4000000",
            "Content-Length: 18446744073709551616","Transfer-Encoding: gzip","Transfer-Encoding: ",
            "Content-Length: \r"+SIZE
        })denied(header,PAGE,2048);
        for(String body:new String[]{
            CHUNK,CHUNK+"0\r\n",CHUNK+"0\r\nX-Trace: missing end","100\r\n"+PAGE,
            "+"+CHUNK+"0\r\n\r\n","FFFFFFFFFFFFFFFF\r\n"+PAGE,"1\r\nAend\r\n"
        })denied(CHUNKS,body,2048);
        denied(CHUNKS+"\r\n"+LENGTH,CHUNK+"0\r\n\r\n",2048);
        InputStream expired=PublicWeb.bounded(new ByteArrayInputStream(new byte[]{1}),System.nanoTime()-1);
        try {
            expired.read();
            throw new AssertionError("Read despite timeout");
        } catch(SocketTimeoutException expected) { }
        System.out.println("PASS: complete reads, early EOF, body size, framing and elapsed time");
    }
}
