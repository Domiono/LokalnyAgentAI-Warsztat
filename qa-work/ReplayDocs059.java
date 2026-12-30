package pl.localagent.ai;

import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import org.json.JSONArray;
import org.json.JSONObject;

/** Desktop JVM only, offline. Run via replay_docs059.py after input verification. */
public final class ReplayDocs059 {
    static String read(Path file) throws Exception {
        return new String(Files.readAllBytes(file), StandardCharsets.UTF_8);
    }

    static String digest(String text) throws Exception {
        byte[] bytes = MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.UTF_8));
        return hex(bytes);
    }

    static String hex(byte[] bytes) {
        StringBuilder out = new StringBuilder();
        for (byte b : bytes) out.append(String.format(Locale.ROOT, "%02x", b & 255));
        return out.toString();
    }

    static String digest(PublicWeb.Page page) throws Exception {
        StringBuilder text = new StringBuilder(page.text).append(page.excerpts).append(page.body)
            .append(page.formatEvidence).append(page.documentRows)
            .append(page.tableCapture.tables).append(page.tableCapture.limited).append(page.tableCapture.skipped);
        for (String[] pair : page.links) text.append(Arrays.asList(pair));
        return digest(text.toString());
    }

    static void indexes(Path folder, JSONObject manifest, String[] args, ThreadMXBean clock) throws Exception {
        if (manifest.length() != 3 || args.length != 7) throw new IllegalArgumentException("Invalid corpus");
        int position = 4;
        for (OfficialDocs.Root root : OfficialDocs.roots("Blender Godot Python")) {
            String name = root.name + ".inv";
            if (!(root.url + "objects.inv").equals(manifest.getJSONObject(name).getString("url")))
                throw new IllegalArgumentException("Unexpected index URL");
            byte[] raw = Files.readAllBytes(folder.resolve(name));
            String expected = args[position++];
            int count = 0;
            List<Long> timings = new ArrayList<>();
            for (int attempt = 0; attempt < Integer.parseInt(args[2]); attempt++) {
                long start = clock.getCurrentThreadCpuTime();
                List<OfficialDocs.Row> records = OfficialDocs.parse(root.url, raw);
                timings.add((clock.getCurrentThreadCpuTime() - start) / 1_000_000);
                count = records.size();
                MessageDigest hash = MessageDigest.getInstance("SHA-256");
                for (OfficialDocs.Row row : records) {
                    hash.update((row.url + "\t" + row.name + "\t" + row.label + "\t" + row.kind + "\n")
                                .getBytes(StandardCharsets.UTF_8));
                }
                if (count == 0 || !hex(hash.digest()).equals(expected))
                    throw new AssertionError("Different records for " + name);
            }
            Collections.sort(timings);
            System.out.println("JVM " + name + " records " + count + " digest " + expected
                    + " CPU ms median " + timings.get(timings.size()/2));
        }
    }

    static void inline(JSONObject manifest, String[] args) throws Exception {
        if (manifest.length() != 13 || args.length != 5) throw new IllegalArgumentException("Invalid corpus");
        JSONArray examples = new JSONArray(read(Paths.get(args[4])));
        if (examples.length() < 13 || examples.length() > 13 * 36) throw new AssertionError("Invalid sample");
        for (int attempt = 0; attempt < Integer.parseInt(args[2]); attempt++) {
            int failures = 0;
            for (int i = 0; i < examples.length(); i++) {
                JSONObject row = examples.getJSONObject(i);
                String url = manifest.getJSONObject(row.getString("file")).getString("url");
                PublicWeb.Page page = PublicWeb.extractDocument(url, row.getString("html").getBytes(StandardCharsets.UTF_8), "text/html");
                if (!page.excerpts.contains(row.getString("expected"))) failures++;
            }
            System.out.println("JVM inline exact " + (examples.length()-failures) + " of " + examples.length());
            if (failures != 0) throw new AssertionError("Paragraphs differ from reference");
        }
    }

    public static void main(String[] args) throws Exception {
        Path folder = Paths.get(args[0]);
        JSONObject manifest = new JSONObject(read(Paths.get(args[1])));
        ThreadMXBean clock = ManagementFactory.getThreadMXBean();
        if (args.length > 3 && "--inline".equals(args[3])) {
            inline(manifest, args);
            return;
        }
        if (args.length > 3 && "--indexes".equals(args[3])) {
            indexes(folder, manifest, args, clock);
            return;
        }
        Map<String,String> outputs = new TreeMap<>();
        List<Long> totals = new ArrayList<>();
        if (args.length != 18 || manifest.length() != 13) throw new IllegalArgumentException("Invalid corpus");
        for (int attempt = 0; attempt < Integer.parseInt(args[2]); attempt++) {
            long total = 0;
            for (Iterator<String> it = manifest.keys(); it.hasNext();) {
                String name = it.next();
                if (!name.matches("[a-z0-9-]+\\.html")) throw new IllegalArgumentException("Invalid name");
                String url = manifest.getJSONObject(name).getString("url");
                byte[] raw = Files.readAllBytes(folder.resolve(name));
                long start = clock.getCurrentThreadCpuTime();
                PublicWeb.Page page = PublicWeb.extractDocument(url, raw, "text/html");
                total += clock.getCurrentThreadCpuTime() - start;
                String checksum = digest(page);
                if (attempt > 0) {
                    if (!outputs.get(name).equals(checksum)) throw new AssertionError("Inconsistent " + name);
                    continue;
                }
                outputs.put(name, checksum);
                if (name.startsWith("python-exception-")) {
                    for (int k = 3; k < args.length; k++)
                        if (DocsLookup059.passage(page.documentRows, args[k]).isEmpty())
                            throw new AssertionError("Missing exception entry in " + name);
                } else {
                    List<String> facts = new ArrayList<>(page.formatEvidence);
                    facts.addAll(page.body);
                    int expected = name.equals("blender-gltf.html") ? 2 : name.equals("godot-export.html") ? 1 : 0;
                    if (FormatSupport059.proof(url, facts).size() != expected)
                        throw new AssertionError("Unexpected format evidence in " + name);
                }
            }
            totals.add(total / 1_000_000);
        }
        System.out.println("JVM output digest " + digest(outputs.toString()));
        List<Long> sorted = new ArrayList<>(totals);
        Collections.sort(sorted);
        System.out.println("JVM thread CPU ms " + totals + " median " + sorted.get(sorted.size()/2));
    }
}
