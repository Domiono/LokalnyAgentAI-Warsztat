package pl.localagent.ai;
import android.graphics.Bitmap;
import java.io.IOException;
import java.io.InterruptedIOException;

/** Convert opaque input bitmap in scanlines: no full additional ARGB int buffer. */
final class BitmapRgb065 {
    static int rowInts(int width){return width;}
    static byte[] opaque(Bitmap bitmap)throws IOException{
        int w=bitmap.getWidth(),h=bitmap.getHeight();
        if(w<16||h<16||w>2048||h>2048)throw new IOException("PNG musi mieć 16–2048 pikseli na bok.");
        byte[] rgb=new byte[w*h*3];int[] row=new int[rowInts(w)];
        for(int y=0;y<h;y++){
            if(Thread.currentThread().isInterrupted())throw new InterruptedIOException("Anulowano konwersję PNG.");
            bitmap.getPixels(row,0,w,0,y,w,1);
            for(int x=0;x<w;x++){
                int p=row[x],i=(y*w+x)*3;
                if((p>>>24)!=255)throw new IOException("PNG musi być nieprzezroczysty.");
                rgb[i]=(byte)(p>>16);rgb[i+1]=(byte)(p>>8);rgb[i+2]=(byte)p;
            }
        }
        return rgb;
    }
}
