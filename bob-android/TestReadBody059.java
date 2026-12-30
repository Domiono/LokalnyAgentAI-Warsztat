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

    public static void main(String[] args)throws Exception {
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
