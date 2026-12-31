package pl.localagent.ai;
import java.util.Locale;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
final class WavCheck055 {
 static final int LIMIT=8*1024*1024;
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|przeanalizuj)\\s+(?:(?:metadane|parametry(?: techniczne)?)\\s+)?(?:dźwięk|dzwiek|audio|wav)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.wav)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static boolean tag(byte[] b,int at,String s){return new String(b,at,4,StandardCharsets.US_ASCII).equals(s);}
 static int u16(byte[] b,int at){return (b[at]&255)|((b[at+1]&255)<<8);}
 static long u32(byte[] b,int at){return (long)u16(b,at)|((long)u16(b,at+2)<<16);}
 static String report(byte[] b){
  if(b.length<44||b.length>LIMIT||!tag(b,0,"RIFF")||!tag(b,8,"WAVE")||u32(b,4)+8!=b.length)throw new IllegalArgumentException("RIFF");
  int pos=12,fmt=-1,start=-1,end=-1;
  while(pos<b.length){
   if(pos+8>b.length)throw new IllegalArgumentException("chunk");
   long n=u32(b,pos+4);int p=pos+8;long e=p+n,next=e+(n&1);
   if(next>b.length)throw new IllegalArgumentException("length");
   if(tag(b,pos,"fmt ")){if(fmt>=0||n!=16)throw new IllegalArgumentException("fmt");fmt=p;}
   else if(tag(b,pos,"data")){if(start>=0||fmt<0)throw new IllegalArgumentException("data");start=p;end=(int)e;}
   pos=(int)next;
  }
  if(fmt<0||start<0)throw new IllegalArgumentException("missing");
  int code=u16(b,fmt),channels=u16(b,fmt+2),align=u16(b,fmt+12),bits=u16(b,fmt+14);long rate=u32(b,fmt+4),byteRate=u32(b,fmt+8);
  if(code!=1||(channels!=1&&channels!=2)||rate<8000||rate>96000||bits!=16||align!=2*channels||byteRate!=rate*align||end==start||(end-start)%align!=0)throw new IllegalArgumentException("PCM");
  int count=(end-start)/2,peak=0,rails=0;long squares=0;
  for(int p=start;p<end;p+=2){int v=(short)u16(b,p);peak=Math.max(peak,Math.abs(v));squares+=(long)v*v;if(v==-32768||v==32767)rails++;}
  return String.format(Locale.ROOT,"WAV PCM 16-bit: %d kanał(y), %d Hz, %.3f s; próbki %d; szczyt %.2f%%; RMS %.2f%%; próbki na granicy zakresu %d.\nTo pomiar cyfrowych próbek, nie ocena głośności odsłuchowej ani dowód przesterowania. Plik bez zmian.",channels,rate,(end-start)/(double)byteRate,count,peak/32768.0*100,Math.sqrt(squares/(double)count)/32768*100,rails);
 }
}
