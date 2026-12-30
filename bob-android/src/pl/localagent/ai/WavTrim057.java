package pl.localagent.ai;
import java.nio.*;
import java.util.regex.*;
final class WavTrim057{
 static final int LIMIT=8*1024*1024;
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:przytnij|usuń|usun)\\s+(?:cyfrową\\s+|cyfrowa\\s+)?(?:ciszę|cisze)\\s+(?:WAV\\s+)?([A-Za-z0-9_./-]{1,160}\\.wav)\\s+do\\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.wav)[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static boolean zero(byte[] b,int at,int align){for(int i=at;i<at+align;i++)if(b[i]!=0)return false;return true;}
 static final class Result{final byte[] data;final int lead,tail,frames,rate;Result(byte[] d,int l,int t,int f,int r){data=d;lead=l;tail=t;frames=f;rate=r;}}
 static Result trim(byte[] b){
  if(b.length<44||b.length>LIMIT||!WavCheck055.tag(b,0,"RIFF")||!WavCheck055.tag(b,8,"WAVE")||!WavCheck055.tag(b,12,"fmt ")||!WavCheck055.tag(b,36,"data")||WavCheck055.u32(b,4)+8!=b.length||WavCheck055.u32(b,16)!=16)throw new IllegalArgumentException("RIFF");
  int code=WavCheck055.u16(b,20),ch=WavCheck055.u16(b,22),align=WavCheck055.u16(b,32),bits=WavCheck055.u16(b,34);
  long rate=WavCheck055.u32(b,24),brate=WavCheck055.u32(b,28),n=WavCheck055.u32(b,40);
  if(code!=1||(ch!=1&&ch!=2)||rate<8000||rate>96000||bits!=16||align!=2*ch||brate!=rate*align||n+44!=b.length||n==0||n%align!=0)throw new IllegalArgumentException("PCM");
  int lo=44,hi=b.length;while(lo<hi&&zero(b,lo,align))lo+=align;while(hi>lo&&zero(b,hi-align,align))hi-=align;
  if(lo==hi||lo==44&&hi==b.length)throw new IllegalArgumentException("empty/no trim");
  byte[] out=new byte[44+hi-lo];System.arraycopy(b,0,out,0,44);System.arraycopy(b,lo,out,44,hi-lo);ByteBuffer.wrap(out).order(ByteOrder.LITTLE_ENDIAN).putInt(4,out.length-8).putInt(40,hi-lo);
  return new Result(out,(lo-44)/align,(b.length-hi)/align,(hi-lo)/align,(int)rate);
 }
}
