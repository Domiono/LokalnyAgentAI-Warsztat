package pl.localagent.ai;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.json.JSONArray;
import org.json.JSONObject;

/** Cooperative cancellation with actual worker threads and delayed UI events, no network. */
public final class TestResearchStop059 {
    static final String A = "https://example.org/a", B = "https://example.org/b";
    static final String TEXT = "Program wymaga co najmniej 4 GB wolnej pamięci RAM.";

    static void ensure(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
    }

    static JSONObject matches() throws Exception {
        JSONArray links = new JSONArray();
        for (String url : Arrays.asList(A, B)) links.put(new JSONObject().put("url", url));
        return new JSONObject().put("links", links);
    }

    static PublicWeb.Page page(String url) throws Exception {
        return PublicWeb.extractPage(url, "<p>" + TEXT + "</p>");
    }

    static void stopInRead(int stopAt) throws Exception {
        ResearchStop059 signal = new ResearchStop059();
        CountDownLatch reading = new CountDownLatch(1), release = new CountDownLatch(1);
        List<String> visited = new ArrayList<>();
        List<Runnable> events = new ArrayList<>();
        AtomicInteger rendered = new AtomicInteger();
        FutureTask<Boolean> flow = new FutureTask<>(() -> {
            try {
                signal.execute(() -> PublicResearch.readResults("program RAM", "program RAM", matches(),
                    msg -> ResearchStop059.deliver(events::add, rendered::incrementAndGet),
                    (u,t,b) -> ResearchStop059.deliver(events::add, rendered::incrementAndGet),
                    Collections.emptySet(), url -> {
                        visited.add(url);
                        if (visited.size() == stopAt) {
                            reading.countDown();
                            ensure(release.await(10, TimeUnit.SECONDS), "click timeout");
                        }
                        return page(url);
                    }));
                return false;
            } catch (ResearchStop059.Cancelled expected) {
                // A worker reused by the next job must not inherit the stop.
                ResearchStop059.check();
                return true;
            }
        });
        Thread thread = new Thread(flow, "research-cancel-test");
        thread.start();
        try {
            ensure(reading.await(10, TimeUnit.SECONDS), "reader timeout");
            ensure(signal.request(), "first click");
            ensure(!signal.request(), "double click");
            ResearchStop059.check(); // not running on the research worker
        } finally {
            release.countDown();
        }
        ensure(flow.get(10, TimeUnit.SECONDS), "partial result escaped");
        ensure(visited.size() == stopAt, "unexpected second read");
        ensure(!signal.finish(), "cancelled result must not be published");
        ensure(!events.isEmpty(), "expected queued progress");
        for (Runnable event : events) event.run();
        ensure(rendered.get() == 0, "stale preview escaped");
    }

    static void stopAtBoundaries() throws Exception {
        ResearchStop059 signal = new ResearchStop059();
        ensure(signal.request(), "stop before work");
        try {
            signal.execute(() -> { throw new AssertionError("ran a cancelled operation"); });
            throw new AssertionError("missing stop before work");
        } catch (ResearchStop059.Cancelled expected) {}
        ResearchStop059.check();

        ResearchStop059 between = new ResearchStop059();
        List<String> visited = new ArrayList<>();
        try {
            between.execute(() -> PublicResearch.readResults("program RAM", "program RAM", matches(),
                message -> {
                    if (message.startsWith("Odczytano")) between.request();
                }, (u,t,b)->{}, Collections.emptySet(), url -> {
                    visited.add(url);
                    return page(url);
                }));
            throw new AssertionError("stop after first preview");
        } catch (ResearchStop059.Cancelled expected) {}
        ensure(visited.equals(Collections.singletonList(A)), "no read after stop");
        ResearchStop059.check();

        ResearchStop059 beforePublish = new ResearchStop059();
        ensure(beforePublish.execute(() -> 42) == 42, "calculation");
        ensure(beforePublish.request() && !beforePublish.finish(), "stop before publish");
        ensure(!beforePublish.request(), "old click must not affect another job");

        ResearchStop059 normal = new ResearchStop059();
        List<Runnable> events = new ArrayList<>();
        AtomicInteger rendered = new AtomicInteger();
        PublicResearch.Result outcome = normal.execute(() -> PublicResearch.readResults(
            "program RAM", "program RAM", matches(), progress -> {},
            (u,t,b) -> ResearchStop059.deliver(events::add, rendered::incrementAndGet),
            Collections.emptySet(), TestResearchStop059::page));
        ensure(outcome.links.length() == 2 && events.size() == 2, "fresh retry");
        events.get(0).run();
        ensure(rendered.get() == 1, "active preview");
        ensure(normal.finish() && !normal.finish() && !normal.request(), "single completion");
        events.get(1).run();
        ensure(rendered.get() == 1, "delayed preview after finish");
    }

    static void priorEvidence() throws Exception {
        PublicResearch.Result complete = PublicResearch.readResults(
            "program RAM", "program RAM", matches(), m->{}, (u,t,b)->{},
            Collections.emptySet(), TestResearchStop059::page);
        JSONObject old = ResearchMore054.anchor("program RAM", complete, Collections.emptySet(), 1);
        String snapshot = old.toString();
        JSONArray history = new JSONArray()
            .put(new JSONObject().put("role", "assistant").put("anchor", old))
            .put(new JSONObject().put("role", "user").put("content", "synthetic request"))
            .put(new JSONObject().put("role", "assistant").put("content", ResearchStop059.MESSAGE));
        ResearchBundle054.Result resumed = ResearchResume054.latest(history);
        ensure(resumed.text.contains("Wróciłem") && resumed.text.contains(A)
               && resumed.text.contains(B) && old.toString().equals(snapshot), "old evidence lost");
        history.put(new JSONObject().put("role", "user").put("context_reset", true));
        ensure(ResearchResume054.latest(history).evidence == null, "reset boundary");
    }

    static void duringLargeDocument() throws Exception {
        String filler = String.join("", Collections.nCopies(3600,
            "<p>Another entry about a separate subject with unrelated facts.</p>"));
        String article = "<main><p>" + TEXT + "</p>" + filler + "</main>";
        String table = "<table>" + String.join("", Collections.nCopies(300,
            "<tr><td>Report</td><td>54</td></tr>")) + "</table>";
        for (String phase : Arrays.asList("parse", "body", "table")) {
            AtomicInteger calls = new AtomicInteger();
            Runnable stop = () -> {
                if (calls.incrementAndGet() == 3) throw new ResearchStop059.Cancelled();
            };
            try {
                if ("parse".equals(phase)) VisibleEvidence.parse(article, stop);
                if ("body".equals(phase)) VisibleEvidence.contentIn(VisibleEvidence.parse(article), stop);
                if ("table".equals(phase)) VisibleEvidence.tablesIn(VisibleEvidence.parse(table), stop);
                throw new AssertionError("Missed interruption during " + phase);
            } catch (ResearchStop059.Cancelled expected) {
                ensure(calls.get() == 3, "unexpected continuation");
            }
        }
        List<JSONObject> prior = new ArrayList<>();
        List<String> visited = new ArrayList<>();
        for (int attempt = 0; attempt < 2; attempt++) {
            ResearchStop059 signal = new ResearchStop059();
            PublicResearch.Result outcome = signal.execute(() -> PublicResearch.readResults(
                "program RAM", "program RAM", matches(), progress -> {}, (u,t,b) -> {},
                Collections.emptySet(), url -> {
                    visited.add(url);
                    return PublicWeb.extractPage(url, A.equals(url) ? article : article.replace("4 GB", "8 GB"));
                }));
            ensure(signal.finish() && outcome.text.contains("[S1] 4 GB, [S2] 8 GB"), "missing values");
            JSONObject a = ResearchMore054.anchor("program RAM", outcome, Collections.emptySet(), 1);
            ensure(a.toString().getBytes("UTF-8").length < 10000, "retained a whole page");
            prior.add(a);
        }
        ensure(visited.equals(Arrays.asList(A, B, A, B)), "extra reads");
        for (JSONObject entry : prior) ensure(entry.getJSONArray("sources").getString(0).equals(A)
            && entry.getJSONArray("sources").getString(1).equals(B), "changed earlier capture");
    }

    public static void main(String[] args) throws Exception {
        stopInRead(1);
        stopInRead(2);
        stopAtBoundaries();
        priorEvidence();
        duringLargeDocument();
        System.out.println("PASS: double stop, races before and after read, stale UI events, retry and prior evidence");
    }
}
