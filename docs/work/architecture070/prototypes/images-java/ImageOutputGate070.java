package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.security.*;
/** Pure Java prototype reusing actual PNG stream scanner. Not an image generator. */
final class ImageOutputGate070 {
 static final int CAP=8*1024*1024,N=512*512;
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte v:b)s.append(String.format(Locale.ROOT,"%02x",v&255));return s.toString();}
 static final class Result {
  String status,byteSha,rgbSha;int channels,count;final int[] lo={255,255,255},hi={0,0,0};double luma;
  public String toString(){return status+" "+byteSha+" "+rgbSha+" "+channels+" "+count+" "+Arrays.toString(lo)+" "+Arrays.toString(hi)+" "+String.format(Locale.ROOT,"%.3f",luma)+" prompt_adherence=unverified photorealism=unverified authentic_photo=false";}
 }
 static Result inspect(byte[] raw)throws Exception {
  if(raw==null||raw.length<33||raw.length>CAP)throw new IOException("FILE_SIZE");
  Result r=new Result();MessageDigest sha=MessageDigest.getInstance("SHA-256");r.byteSha=hex(sha.digest(raw));sha.reset();
  final long[] lum={0,0};final int[] first={-1};final boolean[] varied={false};byte[] rgb=new byte[512*3];
  PngAlpha056.Decoded d=PngAlpha056.scan(raw,new PngAlpha056.Row(){public void accept(int y,int w,int h,int ch,byte[] line)throws Exception{
    if(w!=512||h!=512)throw new IOException("DIMENSIONS");
    if(ch!=3&&ch!=4)throw new IOException("COLOR_PROFILE");
    if(ch==3)sha.update(line);else{for(int x=0;x<w;x++){int s=x*ch,t=x*3;rgb[t]=line[s];rgb[t+1]=line[s+1];rgb[t+2]=line[s+2];}sha.update(rgb);}
    for(int x=0;x<w;x++){
      int i=x*ch,red=line[i]&255,green=line[i+1]&255,blue=line[i+2]&255,p=(red<<16)|(green<<8)|blue;
      if(first[0]<0)first[0]=p;else if(first[0]!=p)varied[0]=true;
      r.lo[0]=Math.min(r.lo[0],red);r.lo[1]=Math.min(r.lo[1],green);r.lo[2]=Math.min(r.lo[2],blue);
      r.hi[0]=Math.max(r.hi[0],red);r.hi[1]=Math.max(r.hi[1],green);r.hi[2]=Math.max(r.hi[2],blue);
      int l=(77*red+150*green+29*blue+128)/256;lum[0]+=l;lum[1]+=(long)l*l;r.count++;
    }
  }});
  if(d.w!=512||d.h!=512||r.count!=N)throw new IOException("DIMENSIONS");
  if(d.zero!=0||d.partial!=0||d.opaque!=N)throw new IOException("NON_OPAQUE");
  r.channels=d.ch;r.rgbSha=hex(sha.digest());double mean=(double)lum[0]/N;r.luma=Math.sqrt(Math.max(0,(double)lum[1]/N-mean*mean));
  r.status=varied[0]?"candidate":"content_hold";return r;
 }
 static byte[] read(InputStream input)throws IOException{
  ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[32768];int n;while((n=input.read(b,0,Math.min(b.length,CAP+1-out.size())))>0){out.write(b,0,n);if(out.size()>CAP)throw new IOException("FILE_SIZE");}return out.toByteArray();
 }
 public static void main(String[] args)throws Exception{
  // QA byte stream only. No path authority or model inference.
  try{Result r=inspect(read(System.in));System.out.println(r);}
  catch(Exception e){System.out.println("held "+e.getClass().getSimpleName()+":"+e.getMessage());System.exit(2);}
 }
}
