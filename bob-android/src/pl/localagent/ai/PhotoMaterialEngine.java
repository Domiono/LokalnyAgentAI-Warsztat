package pl.localagent.ai;
import java.io.*;
import java.util.*;
import org.json.*;

/** Pure Java aligned-crop/material projection. Input is decoded opaque RGB bytes. */
final class PhotoMaterialEngine {
    private static final int[] OFFSETS={-2,0,2};
    static int[] find(int w,int h,byte[] rgb,int axis,int otherStart,int otherEnd){
        int total=axis==0?w:h,step=Math.max(1,total/100),margin=Math.max(2,total/80),minSpan=(int)(total*.76),maxSpan=total-2*margin-1;
        if(maxSpan<minSpan)return new int[]{0,total-1};
        double best=Double.POSITIVE_INFINITY;int from=margin,to=total-margin-1;
        for(int start=margin;start<total-minSpan-margin;start+=step){
            for(int end=start+minSpan;end<total-margin;end+=step){
                double cost=0;int count=0;
                for(int pos=otherStart+1;pos<otherEnd;pos+=Math.max(1,(otherEnd-otherStart)/72)){
                    for(int offset:OFFSETS){
                        int i=axis==0?(pos*w+start+offset)*3:((start+offset)*w+pos)*3;
                        int j=axis==0?(pos*w+end+offset)*3:((end+offset)*w+pos)*3;
                        for(int z=0;z<3;z++)cost+=Math.abs((rgb[i+z]&255)-(rgb[j+z]&255))/3.0;count++;
                    }
                }
                double score=cost/Math.max(1,count)+4*(1-(double)(end-start)/maxSpan);
                if(score<best){best=score;from=start;to=end;}
            }
        }
        return new int[]{from,to};
    }
    static int[] crop(int w,int h,byte[] rgb){
        int[] x=find(w,h,rgb,0,0,h-1),y=find(w,h,rgb,1,x[0],x[1]);
        return new int[]{x[0],y[0],x[1],y[1]};
    }
    /** Square output uses isotropic sampling; center-crop the aligned region instead of stretching it. */
    static int[] squareCrop(int[] crop)throws IOException{
        if(crop==null||crop.length!=4)throw new IOException("Nieprawidłowy obszar źródłowy.");
        int span=Math.min(crop[2]-crop[0],crop[3]-crop[1]);
        if(span<=0)throw new IOException("Nieprawidłowy obszar źródłowy.");
        int left=crop[0]+(crop[2]-crop[0]-span)/2,top=crop[1]+(crop[3]-crop[1]-span)/2;
        return new int[]{left,top,left+span,top+span};
    }
    static MaterialEngine.Maps maps(int w,int h,byte[] rgb,int[] crop,int n,double rough,double strength)throws Exception{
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
        float[] luminance=new float[n*n];int off=Math.max(2,n/80);
        for(int i=0;i<luminance.length;i++)luminance[i]=(float)(.2126*scaled[i*3]+.7152*scaled[i*3+1]+.0722*scaled[i*3+2]);
        MaterialEngine.Maps m=new MaterialEngine.Maps(n);
        // Keep only five height scanlines: the first two for periodic seams,
        // and three rolling scanlines for the normal's adjacent-height samples.
        float[][] rows=new float[5][n];
        float[] previous=null,current=null;
        for(int y=0;y<period;y++){
            if(Thread.interrupted())throw new InterruptedIOException("Anulowano.");
            float[] following=rows[y<2?y:2+(y-2)%3];
            for(int x=0;x<period;x++){
                int i=y*n+x,j=i*3;double avg=0;
                for(int dy=-off;dy<=off;dy+=off)for(int dx=-off;dx<=off;dx+=off)avg+=luminance[((y+dy+period)%period)*n+((x+dx+period)%period)]/9.0;
                float height=(float)MaterialEngine.clamp(.5+(luminance[i]-avg)*strength);
                following[x]=height;
                for(int z=0;z<3;z++)m.color[j+z]=(byte)MaterialEngine.byteValue(scaled[j+z]);
                m.rough[i]=(byte)MaterialEngine.byteValue(rough-.1*(height-.5));m.height[i]=(byte)MaterialEngine.byteValue(height);
            }
            if(y>=2)normalRow(m,y-1,previous,current,following,period);
            previous=current;current=following;
        }
        normalRow(m,0,current,rows[0],rows[1],period);
        normalRow(m,period-1,previous,current,rows[0],period);
        MaterialEngine.edges(m.color,n,3);MaterialEngine.edges(m.normal,n,3);MaterialEngine.edges(m.rough,n,1);MaterialEngine.edges(m.height,n,1);
        return m;
    }
    static int heightFloatCapacity(int n){return Math.multiplyExact(5,n);}
    private static void normalRow(MaterialEngine.Maps m,int y,float[] previous,float[] current,float[] following,int period){
        for(int x=0;x<period;x++){
            int j=(y*m.n+x)*3;
            double dx=(current[(x+1)%period]-current[(x+period-1)%period])*2,dy=(following[x]-previous[x])*2,mag=Math.sqrt(1+dx*dx+dy*dy);
            m.normal[j]=(byte)MaterialEngine.byteValue(.5-.5*dx/mag);
            m.normal[j+1]=(byte)MaterialEngine.byteValue(.5+.5*dy/mag);
            m.normal[j+2]=(byte)MaterialEngine.byteValue(.5+.5/mag);
        }
    }
    static void write(File dir,int w,int h,byte[] rgb,int n,double rough,double strength,String sourceSha)throws Exception{
        if(w<16||h<16||w>2048||h>2048||rgb.length!=w*h*3)throw new IOException("Nieprawidłowe dane PNG.");
        int[] edgeCrop=crop(w,h,rgb),crop=squareCrop(edgeCrop);MaterialEngine.Maps m=maps(w,h,rgb,crop,n,rough,strength);
        JSONObject report=new JSONObject().put("kind","photo_derived").put("source_sha256",sourceSha).put("source_dimensions",new JSONArray().put(w).put(h)).put("aligned_crop",new JSONArray().put(crop[0]).put(crop[1]).put(crop[2]).put(crop[3])).put("resolution",n).put("roughness",rough).put("height_strength",strength).put("note","Mapy wyliczone z koloru, nie pomiar fizyczny. Cienie ze źródła mogą pozostać. Upscaling nie dodaje szczegółów.");
        if(!Arrays.equals(crop,edgeCrop)){
            int retained=(crop[2]-crop[0]+1)*(crop[3]-crop[1]+1);
            report.put("edge_aligned_crop",new JSONArray().put(edgeCrop[0]).put(edgeCrop[1]).put(edgeCrop[2]).put(edgeCrop[3]))
                  .put("crop_mode","center_square_no_stretch").put("source_crop_pixels",new JSONArray().put(retained).put(w*h));
            report.put("note",report.getString("note")+" Kwadrat bez rozciągania: centralny kwadrat obszaru dopasowanego do krawędzi. Zachowano "+((100L*retained+(w*h)/2)/(w*h))+"% pikseli źródłowego kadru przed skalowaniem; reszta pominięta.");
        }
        MaterialEngine.writeMaps(dir,m,report);
    }
}
