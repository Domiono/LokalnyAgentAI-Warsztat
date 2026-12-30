package pl.localagent.ai;
import java.nio.*;
import java.util.regex.*;
final class WavFade059 {
 static final int LIMIT=WavTrim057.LIMIT;
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:dodaj|zrób|zrob)\\s+(?:wyciszenie|fade)\\s+(?:początku i końca|poczatku i konca)\\s+([0-9]{1,4})\\s*ms\\s+w\\s+([A-Za-z0-9_./-]{1,160}\\.wav)\\s+jako\\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.wav)[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(2),m.group(3),m.group(1)}:null;}
 static final class Result{final byte[] data;final int frames,rate,fade;Result(byte[] d,int f,int r,int n){data=d;frames=f;rate=r;fade=n;}}
 static Result convert(byte[] b,int ms){
  if(b.length<44||b.length>LIMIT||!WavCheck055.tag(b,0,"RIFF")||!WavCheck055.tag(b,8,"WAVE")||!WavCheck055.tag(b,12,"fmt ")||!WavCheck055.tag(b,36,"data")||WavCheck055.u32(b,4)+8!=b.length||WavCheck055.u32(b,16)!=16)throw new IllegalArgumentException("RIFF");
  int code=WavCheck055.u16(b,20),ch=WavCheck055.u16(b,22),align=WavCheck055.u16(b,32),bits=WavCheck055.u16(b,34);long rate=WavCheck055.u32(b,24),brate=WavCheck055.u32(b,28),n=WavCheck055.u32(b,40);
  if(code!=1||(ch!=1&&ch!=2)||rate<8000||rate>96000||bits!=16||align!=2*ch||brate!=rate*align||n+44!=b.length||n==0||n%align!=0||ms<1||ms>5000)throw new IllegalArgumentException("PCM");
  int frames=(int)(n/align),fade=(int)(rate*ms/1000);if(fade<2||2L*fade>frames)throw new IllegalArgumentException("overlap");byte[] out=b.clone();ByteBuffer input=ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN),dest=ByteBuffer.wrap(out).order(ByteOrder.LITTLE_ENDIAN);
  for(int i=0;i<fade;i++)for(int side=0;side<2;side++)for(int j=0;j<ch;j++){int frame=side==0?i:frames-1-i;int off=44+frame*align+2*j,v=input.getShort(off);int q=(int)((long)v*i/(fade-1));dest.putShort(off,(short)q);}
  return new Result(out,frames,(int)rate,fade);
 }
 static String report(String[] req,Result r){return "Zapisano osobny WAV "+req[1]+": liniowe narastanie i wyciszenie po "+Integer.parseInt(req[2])+" ms ("+r.fade+" ramek na brzeg), "+r.frames+" ramek, "+r.rate+" Hz. Pierwsza i ostatnia próbka każdego kanału mają zero. Bez zmiany długości, tempa ani oryginału.";}
}
