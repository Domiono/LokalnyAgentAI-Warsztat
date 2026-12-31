package pl.localagent.ai;
import java.io.*;
import java.util.*;

public final class TestPhotoMaterialMemory065 {
    public static void main(String[] args)throws Exception{
        int w=1536,h=1024;
        byte[] rgb=new byte[w*h*3];
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            int i=(y*w+x)*3;
            rgb[i]=(byte)(x*3+y*17);rgb[i+1]=(byte)(x*y+x*7);rgb[i+2]=(byte)(x*11-y*13);
        }
        int[] crop={11,19,w-17,h-21};
        for(int n:new int[]{256,512,1024}){
            MaterialEngine.Maps expected=legacy(w,h,rgb,crop,n,.72,1.35),actual=PhotoMaterialEngine.maps(w,h,rgb,crop,n,.72,1.35);
            if(!Arrays.equals(expected.color,actual.color)||!Arrays.equals(expected.normal,actual.normal)||!Arrays.equals(expected.rough,actual.rough)||!Arrays.equals(expected.height,actual.height))throw new AssertionError("map bytes differ for "+n);
        }
        int removed=1024*1024*4-PhotoMaterialEngine.heightFloatCapacity(1024)*4;
        if(removed!=4173824)throw new AssertionError("wrong ring size "+removed);
        System.out.println("PASS: exact 4 map bytes for 256/512/1024, "+removed+" B height-buffer allocation avoided at 1024; no output changes");
    }
    static MaterialEngine.Maps legacy(int w,int h,byte[] rgb,int[] crop,int n,double rough,double strength)throws Exception{
        if(w<16||h<16||w>2048||h>2048||rgb.length!=w*h*3||!Arrays.asList(256,512,1024).contains(n)||!Double.isFinite(rough)||!Double.isFinite(strength)||rough<.1||rough>1||strength<.2||strength>4)throw new IOException("Nieprawidłowe dane materiału.");
        float[] scaled=new float[n*n*3];
        for(int y=0;y<n;y++){
            if(Thread.interrupted())throw new InterruptedIOException("Anulowano.");
            double sy=crop[1]+(double)y*(crop[3]-crop[1])/(n-1);int ya=(int)sy,yb=Math.min(ya+1,crop[3]);double v=sy-ya;
            for(int x=0;x<n;x++){
                double sx=crop[0]+(double)x*(crop[2]-crop[0])/(n-1);int xa=(int)sx,xb=Math.min(xa+1,crop[2]);double u=sx-xa;
                for(int z=0;z<3;z++)scaled[(y*n+x)*3+z]=(float)((((rgb[(ya*w+xa)*3+z]&255)*(1-u)+(rgb[(ya*w+xb)*3+z]&255)*u)*(1-v)+((rgb[(yb*w+xa)*3+z]&255)*(1-u)+(rgb[(yb*w+xb)*3+z]&255)*u)*v)/255);
            }
        }
        int period=n-1,band=Math.max(3,n/24);
        for(int y=0;y<n;y++)for(int x=0;x<band;x++){
            double u=(double)x/band,weight=.5*(1-u*u*(3-2*u));int a=(y*n+x)*3,b=(y*n+period-x)*3;
            for(int z=0;z<3;z++){float av=scaled[a+z],bv=scaled[b+z];scaled[a+z]=(float)(av*(1-weight)+bv*weight);scaled[b+z]=(float)(bv*(1-weight)+av*weight);}
        }
        for(int y=0;y<band;y++)for(int x=0;x<n;x++){
            double v=(double)y/band,weight=.5*(1-v*v*(3-2*v));int a=(y*n+x)*3,b=((period-y)*n+x)*3;
            for(int z=0;z<3;z++){float av=scaled[a+z],bv=scaled[b+z];scaled[a+z]=(float)(av*(1-weight)+bv*weight);scaled[b+z]=(float)(bv*(1-weight)+av*weight);}
        }
        float[] luminance=new float[n*n],height=new float[n*n];int off=Math.max(2,n/80);
        for(int i=0;i<luminance.length;i++)luminance[i]=(float)(.2126*scaled[i*3]+.7152*scaled[i*3+1]+.0722*scaled[i*3+2]);
        for(int y=0;y<n;y++){
            if(Thread.interrupted())throw new InterruptedIOException("Anulowano.");
            for(int x=0;x<n;x++){int xx=x%period,yy=y%period,i=y*n+x;double avg=0;
                for(int dy=-off;dy<=off;dy+=off)for(int dx=-off;dx<=off;dx+=off)avg+=luminance[((yy+dy+period)%period)*n+((xx+dx+period)%period)]/9.0;
                height[i]=(float)MaterialEngine.clamp(.5+(luminance[i]-avg)*strength);
            }
        }
        MaterialEngine.Maps m=new MaterialEngine.Maps(n);
        for(int y=0;y<n;y++)for(int x=0;x<n;x++){
            int xx=x%period,yy=y%period,i=y*n+x,j=i*3;
            double dx=(height[yy*n+(xx+1)%period]-height[yy*n+(xx+period-1)%period])*2,dy=(height[((yy+1)%period)*n+xx]-height[((yy+period-1)%period)*n+xx])*2,mag=Math.sqrt(1+dx*dx+dy*dy);
            m.normal[j]=(byte)MaterialEngine.byteValue(.5-.5*dx/mag);m.normal[j+1]=(byte)MaterialEngine.byteValue(.5+.5*dy/mag);m.normal[j+2]=(byte)MaterialEngine.byteValue(.5+.5/mag);
            for(int z=0;z<3;z++)m.color[j+z]=(byte)MaterialEngine.byteValue(scaled[j+z]);m.rough[i]=(byte)MaterialEngine.byteValue(rough-.1*(height[i]-.5));m.height[i]=(byte)MaterialEngine.byteValue(height[i]);
        }
        MaterialEngine.edges(m.color,n,3);MaterialEngine.edges(m.normal,n,3);MaterialEngine.edges(m.rough,n,1);MaterialEngine.edges(m.height,n,1);
        return m;
    }
}
