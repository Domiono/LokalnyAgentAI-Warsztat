package pl.localagent.ai;

import android.graphics.Bitmap;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.nio.file.Files;
import java.util.Arrays;

/** Actual Android BitmapFactory and LruCache. Run in an isolated emulator. */
public final class TestPreviewBudget059 {
    static void check(boolean value, String reason) {
        if (!value) throw new AssertionError(reason);
    }
    public static void main(String[] args) throws Exception {
        check(PreviewBudget059.sampleSize(0,20)==0, "zero width");
        check(PreviewBudget059.sampleSize(2049,8)==0, "unexpected size");
        check(PreviewBudget059.sampleSize(1537,20)==4, "must round up");
        File dir = Files.createTempDirectory(new File("/data/local/tmp").toPath(),"preview-").toFile();
        PreviewBudget059 cache = new PreviewBudget059();
        final int[] open = {0};
        Bitmap input = Bitmap.createBitmap(1536,1536,Bitmap.Config.ARGB_8888);
        try {
            for (int n=0; n<12; ++n) {
                input.eraseColor(0xff440000 | n);
                ByteArrayOutputStream stream = new ByteArrayOutputStream();
                check(input.compress(Bitmap.CompressFormat.PNG,100,stream),"encode");
                File file = new File(dir,ChatMedia.save(dir,stream.toByteArray()));
                Bitmap image = cache.load(file);
                check(image!=null && image.getWidth()==768 && image.getHeight()==768,"decode");
                check(image==cache.load(file),"reuse");
                check(cache.cachedBytes()<=PreviewBudget059.CACHE_BYTES,"cache budget");
                check(Arrays.equals(stream.toByteArray(), Files.readAllBytes(file.toPath())),"export bytes");
                cache.track(()->open[0]--);
                open[0]++;
                check(open[0]==Math.min(n+1,4),"visible limit");
            }
            cache.clear();
            check(open[0]==0 && cache.cachedBytes()==0,"trim");
            System.out.println("PASS: 12 Android full-size PNGs, 4 previews, 8 MiB cache, clear and original bytes");
        } finally {
            input.recycle();
            File[] files=dir.listFiles();
            if(files!=null)for(File file:files)file.delete();
            dir.delete();
        }
    }
}
