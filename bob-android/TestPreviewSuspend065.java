package pl.localagent.ai;
import android.graphics.Bitmap;
import java.io.*;
import java.nio.file.Files;
import java.util.Arrays;

public final class TestPreviewSuspend065 {
    static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
    static class View implements Runnable{
        final PreviewBudget059 cache;final File file;
        Bitmap image;int loads;
        View(PreviewBudget059 cache,File file){this.cache=cache;this.file=file;}
        public void run(){
            image=cache.load(file);need(image!=null,"missing preview");loads++;
            cache.track(()->image=null,this);
        }
    }
    public static void main(String[] args)throws Exception{
        File parent=new File("/data/local/tmp");if(!parent.isDirectory())parent=new File(System.getProperty("java.io.tmpdir"));
        File dir=Files.createTempDirectory(parent.toPath(),"bob-preview065-").toFile();
        PreviewBudget059 cache=new PreviewBudget059();
        Bitmap source=Bitmap.createBitmap(1536,1536,Bitmap.Config.ARGB_8888);
        View[] views=new View[4];byte[][] originals=new byte[4][];
        try{
            for(int i=0;i<4;i++){
                source.eraseColor(0xff115500|i);
                ByteArrayOutputStream out=new ByteArrayOutputStream();need(source.compress(Bitmap.CompressFormat.PNG,100,out),"encode");
                originals[i]=out.toByteArray();views[i]=new View(cache,new File(dir,ChatMedia.save(dir,originals[i])));
                views[i].run();
            }
            need(cache.cachedBytes()>0&&cache.openedCount()==4,"initial");
            cache.suspendViews();
            need(cache.cachedBytes()==0&&cache.openedCount()==0&&cache.deferredCount()==4,"suspend");
            for(View view:views)need(view.image==null,"view retained bitmap");
            cache.resumeViews();
            need(cache.cachedBytes()>0&&cache.openedCount()==4&&cache.deferredCount()==0,"resume");
            for(View view:views)need(view.image!=null&&view.loads==2,"reopened once");
            cache.suspendViews();
            // The chat changed while obscured. Old attached rows are removed,
            // so their reopen closures must not be used by the new history.
            cache.releaseViews();
            need(cache.deferredCount()==0,"old suspended rows");
            View newView=new View(cache,views[0].file);
            cache.defer(newView);
            need(cache.cachedBytes()==0&&newView.loads==0,"hidden decoded preview");
            cache.resumeViews();
            need(newView.loads==1&&cache.openedCount()==1,"only current history reopened");
            for(View view:views)need(view.loads==2&&view.image==null,"old image reopened");
            for(int i=0;i<4;i++)need(Arrays.equals(originals[i],Files.readAllBytes(views[i].file.toPath())),"changed exported file");
            cache.clear();
            need(cache.cachedBytes()==0&&cache.openedCount()==0&&cache.deferredCount()==0,"trim");
            System.out.println("PASS: actual Android bitmaps released from cache and views while hidden; reopen current history only, originals byte-identical");
        }finally{source.recycle();cache.clear();File[] files=dir.listFiles();if(files!=null)for(File f:files)f.delete();dir.delete();}
    }
}
