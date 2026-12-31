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
    private static final class OpenView {
        final Runnable close,reopen;
        OpenView(Runnable close,Runnable reopen){this.close=close;this.reopen=reopen;}
    }
    private final ArrayDeque<OpenView> opened = new ArrayDeque<>();
    // Only closures (no decoded bitmaps). They belong to currently attached
    // chat rows, and are discarded when the history is rendered afresh.
    private final ArrayDeque<Runnable> deferred=new ArrayDeque<>();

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
        if(!ChatMedia.matchesFile(file,ArtifactPhoto.MAX_PNG))return null;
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

    void track(Runnable close){track(close,null);}
    void track(Runnable close,Runnable reopen) {
        while (opened.size() >= MAX_OPEN) opened.removeFirst().close.run();
        opened.addLast(new OpenView(close,reopen));
    }

    void defer(Runnable reopen){
        if(reopen==null)return;
        while(deferred.size()>=MAX_OPEN)deferred.removeFirst();
        deferred.addLast(reopen);
    }

    // Leaving the chat or backgrounding the activity drops all strong
    // bitmap references. Reopening the same attached rows is lazy.
    void suspendViews(){
        while(!opened.isEmpty()){
            OpenView view=opened.removeFirst();
            view.close.run();defer(view.reopen);
        }
        images.evictAll();
    }

    void resumeViews(){
        ArrayDeque<Runnable> pending=new ArrayDeque<>(deferred);
        deferred.clear();
        while(!pending.isEmpty())pending.removeFirst().run();
    }

    void releaseViews() {
        while (!opened.isEmpty()) opened.removeFirst().close.run();
        deferred.clear();
    }

    void clear() {
        releaseViews();
        images.evictAll();
    }

    int cachedBytes() { return images.size(); }
    int openedCount(){return opened.size();}
    int deferredCount(){return deferred.size();}
}
