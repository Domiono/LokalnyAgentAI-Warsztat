package pl.localagent.ai;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.util.LruCache;
import java.io.File;
import java.util.ArrayDeque;

/** Screen-local previews. Never resizes the stored PNG or the file offered for export. */
final class PreviewBudget059 {
    static final int MAX_OPEN = 4;
    static final int EDGE = 768;
    static final int CACHE_BYTES = 8 * 1024 * 1024;

    private final LruCache<String,Bitmap> images = new LruCache<String,Bitmap>(CACHE_BYTES) {
        @Override protected int sizeOf(String key, Bitmap value) {
            return Math.max(1, value.getAllocationByteCount());
        }
    };
    private final ArrayDeque<Runnable> opened = new ArrayDeque<>();

    static int sampleSize(int width, int height) {
        if (width <= 0 || height <= 0 || width > 2048 || height > 2048) return 0;
        int sample = 1;
        while (Math.max(width,height) > EDGE * sample) sample *= 2;
        return sample;
    }

    Bitmap load(File file) {
        if (!ChatMedia.validName(file.getName()) || !file.isFile()) return null;
        // The name is the content hash issued by ChatMedia.save.
        String key = file.getName();
        Bitmap image = images.get(key);
        if (image != null && !image.isRecycled()) return image;
        BitmapFactory.Options options = new BitmapFactory.Options();
        options.inJustDecodeBounds = true;
        BitmapFactory.decodeFile(file.getAbsolutePath(), options);
        int sample = sampleSize(options.outWidth, options.outHeight);
        if (sample == 0) return null;
        options.inJustDecodeBounds = false;
        options.inSampleSize = sample;
        options.inScaled = false;
        options.inPreferredConfig = Bitmap.Config.ARGB_8888;
        image = BitmapFactory.decodeFile(file.getAbsolutePath(), options);
        if (image == null || image.getAllocationByteCount() > EDGE * EDGE * 4) return null;
        images.put(key, image);
        return image;
    }

    void track(Runnable close) {
        while (opened.size() >= MAX_OPEN) opened.removeFirst().run();
        opened.addLast(close);
    }

    void releaseViews() {
        while (!opened.isEmpty()) opened.removeFirst().run();
    }

    void clear() {
        releaseViews();
        images.evictAll();
    }

    int cachedBytes() { return images.size(); }
}
