package pl.localagent.ai;

import java.io.InterruptedIOException;
import java.util.zip.CRC32;

/** Compare actual map samples, not the PNG compressor or the phone display. */
public final class TestSurfaceDetail059 {
    private static final String[][] CHECKS = {
        {"asphalt", "c3119167", "bda16465", "862a05c8", "f21a6bb1"},
        {"brick", "73684984", "e194f0ba", "476843f3", "44f14df8"},
        {"concrete", "f15abaa3", "a9531fb1", "ff2108df", "2e8fe1d9"},
        {"wood", "51eeae77", "ae2f58c7", "95a0bfaa", "ae1065e5"},
        {"stone", "5fcb62d8", "a34fb642", "3aac2d38", "0f1e3965"},
        {"metal", "c56ca573", "44b1ced1", "001a13a5", "d58524a2"},
        {"fabric", "b335e4f5", "dd3271a4", "b1997e89", "8bd30736"},
        {"sand", "d7d41c41", "192706bb", "0677eb12", "fe76316c"}
    };

    static void ensure(boolean ok, String label) {
        if (!ok) throw new AssertionError(label);
    }

    public static void main(String[] args) throws Exception {
        ensure(CHECKS.length == MaterialProtocol.KINDS.length, "preset count");
        for (String[] row : CHECKS) {
            String kind = row[0];
            MaterialEngine.Maps maps = MaterialEngine.generate(MaterialProtocol.preset(kind, 256, 1234));
            byte[][] buffers = {maps.color, maps.normal, maps.rough, maps.height};
            for (int i = 0; i < buffers.length; i++) {
                CRC32 checksum = new CRC32();
                checksum.update(buffers[i]);
                ensure(checksum.getValue() == Long.parseLong(row[i+1], 16), kind + " map " + i);
                int channels=i<2?3:1;
                ensure(MaterialEngine.edgesEqual(buffers[i], 256, channels), kind + " edges");
                byte[] encoded=MaterialEngine.png(256,buffers[i],channels);
                ensure(PbrVerify054.map(encoded,256,channels),kind+" stored image");
                ensure(java.util.Arrays.equals(PngAlpha056.decode(encoded).pixels,buffers[i]),
                        kind+" retained pixel data");
            }
            for (int i = 0; i < maps.normal.length; i += 3*193) {
                double sum = 0;
                for (int k = 0; k < 3; k++) {
                    double c = (maps.normal[i+k]&255)/127.5 - 1;
                    sum += c*c;
                }
                ensure(Math.abs(Math.sqrt(sum)-1) < .008, kind + " normal");
            }
            for (int n : new int[]{256, 512, 1024}) {
                int scale = n == 256 ? 8 : n == 512 ? 3 : 1;
                SurfaceDetail059 a = new SurfaceDetail059(kind, n, scale, 0, .28);
                SurfaceDetail059 b = new SurfaceDetail059(kind, n, scale, 0, .72);
                SurfaceDetail059 other = new SurfaceDetail059(kind, n, scale, Integer.MAX_VALUE, .28);
                for (int x : new int[]{0, 4, 89, 114}) {
                    a.sample(x, 73);
                    b.sample(x+n-1, 73+n-1);
                    other.sample(x, 73);
                    ensure(a.height == b.height && a.tone == b.tone, kind + " wrap");
                    ensure(Math.abs(b.roughness-a.roughness-.44) < 1e-8, kind + " roughness");
                    ensure(a.height != other.height || a.tone != other.tone, kind + " seed");
                }
            }
        }
        boolean stopped = false;
        Thread.currentThread().interrupt();
        try {
            MaterialEngine.generate(MaterialProtocol.preset("wood", 256, 1234));
        } catch (InterruptedIOException expected) {
            stopped = true;
        } finally {
            Thread.interrupted();
        }
        ensure(stopped, "interrupted generation");
        System.out.println("PASS: 8 materials, 32 raw map checksums, seams, normals, seed, roughness, cancellation");
    }
}
