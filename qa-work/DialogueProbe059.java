package pl.localagent.ai;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;

/** Desktop-only parity test harness. Input and output are synthetic TSV, no chat history. */
public final class DialogueProbe059 {
    public static void main(String[] args) throws Exception {
        BufferedReader reader = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        BufferedWriter writer = new BufferedWriter(new OutputStreamWriter(System.out, StandardCharsets.UTF_8));
        String line;
        while ((line = reader.readLine()) != null) {
            String[] fields = line.split("\t", 2);
            Everyday059.Result result = Everyday059.run(fields[1], fields[0]);
            String answer = result == null ? "" : result.answer;
            String context = result == null || result.context == null ? "" : result.context;
            writer.write(answer);
            writer.write("\t");
            writer.write(context);
            writer.newLine();
        }
        writer.flush();
    }
}
