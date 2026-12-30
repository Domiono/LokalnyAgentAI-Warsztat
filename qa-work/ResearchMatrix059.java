package pl.localagent.ai;

import java.io.ByteArrayInputStream;
import java.io.PrintWriter;
import java.net.SocketTimeoutException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Base64;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONObject;

/** Desktop JVM companion to research_matrix059.py. No network or Android package. */
public final class ResearchMatrix059 {
    private static PublicWeb.Page read(String url, String frame) throws Exception {
        if (frame.isEmpty()) throw new SocketTimeoutException("fixture timeout");
        ByteArrayInputStream in = new ByteArrayInputStream(Base64.getDecoder().decode(frame));
        if (!"HTTP/1.1 200 OK".equals(PublicHttpHeaders.line(in, 120))) {
            throw new AssertionError("Unexpected fixture status");
        }
        Map<String,String> headers = PublicHttpHeaders.read(in);
        byte[] raw = PublicWeb.body(in, headers, 2 * 1024 * 1024);
        return PublicWeb.extractDocument(url, raw, headers.get("content-type"));
    }

    private static JSONArray controls(JSONObject anchor) {
        JSONArray out = new JSONArray();
        for (SourceLinks053.Link link : SourceLinks053.verified(anchor)) {
            out.put(new JSONArray().put(link.number).put(link.url));
        }
        return out;
    }

    private static JSONArray quotes(JSONObject anchor) throws Exception {
        JSONArray rows = anchor.getJSONArray("read_sources"), out = new JSONArray();
        for (int i = 0; i < rows.length(); i++) {
            out.put(new JSONArray(ResearchAudit059.quoted(rows.getJSONObject(i))));
        }
        return out;
    }

    private static JSONObject run(JSONObject search, JSONArray frames, int[] variant) throws Exception {
        String query = search.getString("query");
        List<String> reads = new ArrayList<>(), progress = new ArrayList<>();
        JSONArray previews = new JSONArray();
        PublicResearch.Result answer = PublicResearch.readResults(query, query, search, progress::add,
            (url, title, text) -> previews.put(new JSONArray().put(url).put(text)),
            Collections.emptySet(), url -> {
                int i = reads.size();
                reads.add(url);
                return read(url, frames.getJSONArray(i).getString(variant[i]));
            });
        JSONObject anchor = ResearchMore054.anchor(query, answer, Collections.emptySet(), 1);
        ResearchBundle054.Result summary = ResearchBundle054.combine(anchor);
        String report = ResearchExport054.report(anchor);
        String pair = "Czy zrodla S" + Math.max(2, answer.links.length()) + " i S1 sie zgadzaja?";
        String audit = ResearchAudit059.result(summary.evidence, ResearchAudit059.request(pair)).answer;
        return new JSONObject().put("reads", new JSONArray(reads)).put("previews", previews)
            .put("progress", new JSONArray(progress)).put("text", answer.text).put("links", answer.links)
            .put("controls", controls(anchor)).put("quotes", quotes(anchor)).put("audit", audit)
            .put("summary", summary.text).put("bundle_controls", controls(summary.evidence))
            .put("bundle_quotes", quotes(summary.evidence)).put("report", report == null ? "" : report);
    }

    public static void main(String[] args) throws Exception {
        byte[] bytes = Files.readAllBytes(Paths.get(args[0]));
        JSONObject fixtures = new JSONObject(new String(bytes, StandardCharsets.UTF_8));
        JSONObject search = fixtures.getJSONObject("search");
        JSONArray frames = fixtures.getJSONArray("frames");
        try (PrintWriter out = new PrintWriter(Files.newBufferedWriter(Paths.get(args[1]), StandardCharsets.UTF_8))) {
            for (int a = 0; a < 10; a++) {
                for (int b = 0; b < 10; b++) {
                    for (int c = 0; c < 10; c++) out.println(run(search, frames, new int[]{a, b, c}));
                }
            }
            if (out.checkError()) throw new AssertionError("Unable to write test results");
        }
    }
}
