package pl.localagent.ai;

import java.io.File;
import java.io.IOException;
import java.io.InterruptedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Arrays;
import org.json.JSONObject;

public final class TestMaterialRetry059 {
    static void ensure(boolean ok, String label) {
        if (!ok) throw new AssertionError(label);
    }

    public static void main(String[] args) throws Exception {
        Path tmp = Paths.get("Dalvik".equals(System.getProperty("java.vm.name")) ?
                "/data/local/tmp" : System.getProperty("java.io.tmpdir"));
        File root = Files.createTempDirectory(tmp, "bob-retry-qa-").toFile();
        File dir = new File(root, "complete");
        try {
            JSONObject recipe = MaterialProtocol.preset("wood",256,21);
            JSONObject report = new JSONObject().put("recipe",recipe);
            MaterialEngine.Maps maps = MaterialEngine.generate(recipe);
            maps.rough[0] ^= 1;
            boolean bad = false;
            try {
                MaterialEngine.writeMaps(dir,maps,report);
            } catch (IOException expected) {
                bad = true;
            }
            ensure(bad && root.list().length==0, "partial output removed");
            maps.rough[0] ^= 1;
            boolean stopped = false;
            Thread.currentThread().interrupt();
            try {
                MaterialEngine.writeMaps(dir,maps,report);
            } catch (InterruptedIOException expected) {
                stopped = true;
            } finally {
                Thread.interrupted();
            }
            ensure(stopped && root.list().length==0, "interrupted");
            MaterialEngine.writeMaps(dir,maps,report);
            ensure(dir.list().length==5 && root.list().length==1, "complete output");
            for (int i=0; i<4; i++) {
                byte[] data = Files.readAllBytes(new File(dir,PbrVerify054.NAMES[i]).toPath());
                ensure(PbrVerify054.map(data,256,i<2?3:1), "verified");
            }
            Path original = new File(dir,"basecolor.png").toPath();
            byte[] color = Files.readAllBytes(original);
            boolean refused = false;
            try {
                MaterialEngine.writeMaps(dir,maps,report);
            } catch (IOException expected) {
                refused = true;
            }
            ensure(refused && Arrays.equals(color,Files.readAllBytes(original)), "no replacement");
        } finally {
            File[] files = dir.listFiles();
            if(files!=null)for(File file : files)Files.delete(file.toPath());
            Files.deleteIfExists(dir.toPath());
            Files.delete(root.toPath());
        }
        System.out.println("PASS: failed third map, cancellation, retry, four verified maps, no overwrite");
    }
}
