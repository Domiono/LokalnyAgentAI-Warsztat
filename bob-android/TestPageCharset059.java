package pl.localagent.ai;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.SequenceInputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONObject;

/** Exact Polish text through the production HTTP parsers. No network access. */
public final class TestPageCharset059 {
    static final String URL = "https://example.org/a";
    static final String TEXT = "Zażółć gęślą jaźń. Aplikacja potrzebuje 4 GB wolnej pamięci.";
    static final String HTML = "<p>" + TEXT + "</p>";
    static final String TYPE = "text/html";
    static final String ISSUE = "niepotwierdzone kodowanie tekstu";

    static byte[] utf(String value) { return value.getBytes(StandardCharsets.UTF_8); }

    static PublicWeb.Page page(String type, byte[] raw) throws IOException {
        String fields = "Content-Type: " + type + "\r\nContent-Length: " + raw.length + "\r\n\r\n";
        SequenceInputStream input = new SequenceInputStream(new ByteArrayInputStream(utf(fields)),
                                                          new ByteArrayInputStream(raw));
        Map<String,String> headers = PublicHttpHeaders.read(input);
        return PublicWeb.extractDocument(URL, PublicWeb.body(input, headers, 2 * 1024 * 1024), headers.get("content-type"));
    }

    static void exact(String type, byte[] raw) throws IOException {
        PublicWeb.Page result = page(type, raw);
        if (!result.documentRows.equals(Collections.singletonList(TEXT))
                || !result.body.equals(Collections.singletonList(TEXT)))
            throw new AssertionError("altered paragraph");
    }

    static void denied(String type, byte[] raw) throws IOException {
        try {
            page(type, raw);
            throw new AssertionError("unverified declaration or bytes accepted");
        } catch (PageCharset059.Invalid expected) {
            if (!ISSUE.equals(PublicWeb.issue(expected)) || expected.getMessage().contains("untrusted"))
                throw new AssertionError("private diagnostic");
        }
    }

    static void declarations() throws Exception {
        byte[] old = HTML.getBytes("windows-1250");
        exact(TYPE, utf(HTML));
        exact(TYPE, utf("\ufeff" + HTML));
        exact("text/html; charset=UTF8", utf("\ufeff<meta charset='utf-8'>" + HTML));
        exact("text/html; ChaRseT = Windows-1250", old);
        exact("text/html; charset='cp1250'", old);
        exact("text/html; charset=\"ISO-8859-2\"", HTML.getBytes("ISO-8859-2"));
        exact("application/xhtml+xml; charset=latin2", HTML.getBytes("ISO-8859-2"));
        exact(TYPE, ("<meta charset=Windows-1250>" + HTML).getBytes("windows-1250"));
        exact(TYPE, ("<head><title>Opis</title><meta http-equiv=\"content-type\" " +
              "content=\"text/html; charset=ISO-8859-2\"></head>" + HTML).getBytes("ISO-8859-2"));
        exact(TYPE, ("<style>pre{display:none}</style><meta charset=CP1250>" + HTML).getBytes("windows-1250"));
        for (String prefix : new String[]{"<!-- <meta charset=cp1250> -->",
                "<script>'<meta charset=cp1250>'</script>", "<title><meta charset=cp1250></title>",
                "<body><meta charset=cp1250>", "Text <meta charset=cp1250>",
                new String(new char[1024]).replace('\0', ' ') + "<meta charset=cp1250>"}) {
            if (!page(TYPE, utf(prefix + HTML)).documentRows.contains(TEXT))
                throw new AssertionError("article or comment changed charset");
        }
        for (String[] test : new String[][]{{"ascii", "US-ASCII", "A brief manual in English."},
                {"windows-1252", "windows-1252", "Un café vaut 1 €."},
                {"latin1", "ISO-8859-1", "Une spécialité française."}}) {
            PublicWeb.Page read = page("text/plain; charset=" + test[0], test[2].getBytes(test[1]));
            if (!read.documentRows.equals(Collections.singletonList(test[2])))
                throw new AssertionError("damaged plain text");
        }
        String manual = "<meta charset=unknown><a href=\"/qa\">" + TEXT + "</a>&amp;"
                        + "<table><tr><td>test</td></tr></table>";
        PublicWeb.Page plain = page("text/plain; charset=cp1250", manual.getBytes("windows-1250"));
        if (!plain.documentRows.equals(Collections.singletonList(manual))
                || !plain.links.isEmpty() || !plain.tableCapture.tables.isEmpty())
            throw new AssertionError("literal markup became active");

        denied(TYPE, old);
        denied("text/html; charset=utf-8", old);
        denied("text/html; charset=ascii", utf(HTML));
        denied("text/html; charset=untrusted", utf(HTML));
        denied("text/html; charset", utf(HTML));
        denied("text/html; charset=utf-8; charset=utf-8", utf(HTML));
        denied("text/html; charset=cp1250", utf("\ufeff" + HTML));
        denied(TYPE, utf("\ufeff<meta charset=cp1250>" + HTML));
        denied("text/html; charset=latin2", utf("<meta charset=utf8>" + HTML));
        denied(TYPE, ("<meta charset=latin2><meta charset=cp1250>" + HTML).getBytes("windows-1250"));
        denied(TYPE, utf(HTML + "\0"));
        denied(TYPE, new byte[]{(byte)0xc3});
        denied("text/plain; charset=iso-8859-1", new byte[]{(byte)0x81});
        denied(TYPE, new byte[]{(byte)0xed, (byte)0xa0, (byte)0x80});
        try {
            page("application/octet-stream", utf(HTML));
            throw new AssertionError("accepted binary");
        } catch (IOException expected) {
            if (!PublicWeb.issue(expected).equals("nieobsługiwany typ odpowiedzi")) throw expected;
        }
    }

    static void preserve() throws Exception {
        String query = "aplikacja";
        JSONObject matches = new JSONObject().put("links", new JSONArray().put(new JSONObject().put("url", URL)));
        PublicResearch.Result prior = PublicResearch.readResults(query, query, matches, m->{}, (u,t,b)->{},
            Collections.emptySet(), u -> page(TYPE, utf(HTML.replace("4 GB", "2 GB"))));
        JSONObject old = ResearchMore054.anchor(query, prior, Collections.emptySet(), 1);
        String snapshot = old.toString();
        PublicResearch.Reader invalid = u -> page(TYPE, HTML.getBytes("windows-1250"));
        List<String> previews = new ArrayList<>();
        PublicResearch.Result missed = PublicResearch.readResults(query, query, matches,
            m->{}, (u,t,b)->previews.add(u), Collections.emptySet(), invalid);
        if (!previews.isEmpty() || missed.links.length()!=0 || missed.text.contains(TEXT))
            throw new AssertionError("evidence from unreadable source");
        ResearchRefresh054.Result failed = ResearchRefresh054.run(old, 1, invalid);
        if (failed.evidence != old || !failed.text.contains(ISSUE) || !failed.text.contains("Zachowuję poprzednie"))
            throw new AssertionError("lost previous evidence");
        ResearchRefresh054.Result retry = ResearchRefresh054.run(old, 1,
            u -> page("text/html; charset=cp1250", HTML.getBytes("windows-1250")));
        if (!retry.text.contains(TEXT) || !retry.evidence.getJSONArray("excerpts").toString().contains(TEXT)
                || !snapshot.equals(old.toString())) throw new AssertionError("incorrect explicit retry");
    }

    public static void main(String[] args) throws Exception {
        declarations();
        preserve();
        System.out.println("PASS: verified page encoding, literal plain text and recovery after invalid bytes");
    }
}
