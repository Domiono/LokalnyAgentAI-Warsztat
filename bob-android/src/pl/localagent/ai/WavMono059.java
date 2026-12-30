package pl.localagent.ai;
import java.nio.*;
import java.util.regex.*;
final class WavMono059 {
 static final int LIMIT=WavTrim057.LIMIT;
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:zamień|zamien|konwertuj|przekonwertuj)\\s+(?:WAV\\s+)?([A-Za-z0-9_./-]{1,160}\\.wav)\\s+na\\s+mono\\s+(?:jako|do)\\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.wav)[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static final class Result{final byte[] data; final int frames,rate,saved;Result(byte[] d,int f,int r,int s){data=d;frames=f;rate=r;saved=s;}}
 static Result convert(byte[] b){if(b.length<44||b.length>LIMIT||!WavCheck055.tag(b,0,"RIFF")||!WavCheck055.tag(b,8,"WAVE")||!WavCheck055.tag(b,12,"fmt ")||!WavCheck055.tag(b,36,"data")||WavCheck055.u32(b,4)+8!=b.length||WavCheck055.u32(b,16)!=16)throw new IllegalArgumentException("RIFF");int code=WavCheck055.u16(b,20),ch=WavCheck055.u16(b,22),align=WavCheck055.u16(b,32),bits=WavCheck055.u16(b,34);long rate=WavCheck055.u32(b,24),brate=WavCheck055.u32(b,28),n=WavCheck055.u32(b,40);if(code!=1||ch!=2||rate<8000||rate>96000||bits!=16||align!=4||brate!=rate*4||n+44!=b.length||n==0||n%4!=0)throw new IllegalArgumentException("PCM stereo");
  byte[] out=new byte[44+(int)n/2];System.arraycopy(b,0,out,0,44);ByteBuffer input=ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN),dest=ByteBuffer.wrap(out).order(ByteOrder.LITTLE_ENDIAN);dest.putInt(4,out.length-8);dest.putShort(22,(short)1);dest.putInt(28,(int)rate*2);dest.putShort(32,(short)2);dest.putInt(40,(int)n/2);for(int i=0;i<n/4;i++){int v=(input.getShort(44+4*i)+input.getShort(46+4*i))/2;dest.putShort(44+2*i,(short)v);}return new Result(out,(int)n/4,(int)rate,b.length-out.length);
 }
 static String report(String[] req,Result r){return "Zapisano osobny WAV "+req[1]+": stereo → mono, "+r.frames+" ramek, "+r.rate+" Hz, 16-bit. Oszczędzono "+r.saved+" B. Średnia L/R; przeciwfazowe sygnały mogą się osłabić. Bez zmiany tempa i oryginału.";}
}
