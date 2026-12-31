package pl.localagent.ai;
import android.graphics.Bitmap;
import java.io.IOException;

public final class TestBitmapRgb065{
    public static void main(String[] args)throws Exception{
        int n=2048;
        Bitmap image=Bitmap.createBitmap(n,n,Bitmap.Config.ARGB_8888);
        try{
            int[] row=new int[n];
            for(int y=0;y<n;y++){
                for(int x=0;x<n;x++)row[x]=color(x,y);
                image.setPixels(row,0,n,0,y,n,1);
            }
            byte[] rgb=BitmapRgb065.opaque(image);
            if(rgb.length!=n*n*3)throw new AssertionError("length");
            for(int y=0;y<n;y++)for(int x=0;x<n;x++){
                int original=color(x,y),i=(y*n+x)*3;
                if(rgb[i]!=(byte)(original>>16)||rgb[i+1]!=(byte)(original>>8)||rgb[i+2]!=(byte)original)
                    throw new AssertionError("changed pixels");
            }
            int removed=(n*n-BitmapRgb065.rowInts(n))*4;
            if(removed!=16769024)throw new AssertionError("row bounds");
            image.setPixel(0,0,0x77000000);
            try{BitmapRgb065.opaque(image);throw new AssertionError("alpha accepted");}
            catch(IOException expected){}
            System.out.println("PASS: exact 2048x2048 opaque RGB bytes; alpha rejected; "+removed+" B ARGB scratch allocation avoided");
        }finally{image.recycle();}
    }
    static int color(int x,int y){return 0xff000000|(((x*13+y*7)&255)<<16)|(((x*17-y*3)&255)<<8)|((x*y+y)&255);}
}
