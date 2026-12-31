package pl.localagent.ai;
import java.nio.*;import java.util.*;
public final class TestWavTrimFollow068{
 static byte[] pcm(int ch,int... samples){ByteBuffer b=ByteBuffer.allocate(44+2*samples.length).order(ByteOrder.LITTLE_ENDIAN);b.put("RIFF".getBytes(java.nio.charset.StandardCharsets.US_ASCII)).putInt(36+2*samples.length).put("WAVEfmt ".getBytes(java.nio.charset.StandardCharsets.US_ASCII)).putInt(16).putShort((short)1).putShort((short)ch).putInt(8000).putInt(16000*ch).putShort((short)(2*ch)).putShort((short)16).put("data".getBytes(java.nio.charset.StandardCharsets.US_ASCII)).putInt(2*samples.length);for(int x:samples)b.putShort((short)x);return b.array();}
 public static void main(String[] args)throws Exception{
  String[] valid={"Zrób osobną kopię nagrania bez ciszy na początku i końcu","Zrob osobna kopie nagrania bez ciszy na poczatku i koncu","Usuń ciszę z początku i z końca w nowej kopii","Wytnij ciszę z obu brzegów jako Wynik.wav"};
  for(String q:valid)if(!WavTrimFollow068.parse(q).kind.equals("copy"))throw new AssertionError(q);
  if(!WavTrimFollow068.parse("Usuń ciszę z początku i końca").kind.equals("offer"))throw new AssertionError("offer");
  String[] mixed={"Zrób osobną kopię nagrania bez ciszy na początku i końcu i wyślij","Zrób kopię bez ciszy na początku i końcu, usuń oryginał","Usuń ciszę z początku w nowej kopii","Wytnij ciszę z obu brzegów jako Wynik.wav; nadpisz"};
  for(String q:mixed)if(!WavTrimFollow068.parse(q).kind.equals("hold"))throw new AssertionError(q);
  byte[] source=pcm(1,0,0,1200,0,-8,32767,0,0,0),expected=pcm(1,1200,0,-8,32767);
  WavTrimFollow068.Prepared r=WavTrimFollow068.prepareBytes(source);if(r.before!=9||r.frames!=4||r.lead!=2||r.tail!=3||r.ch!=1||r.rate!=8000||!Arrays.equals(r.data,expected))throw new AssertionError("retained mono sample bytes");
  r=WavTrimFollow068.prepareBytes(pcm(2,0,0,1,-2,0,0));if(r.before!=3||r.frames!=1||r.ch!=2||!Arrays.equals(r.data,pcm(2,1,-2)))throw new AssertionError("whole stereo frames");
  if(!WavTrimFollow068.safeName("Folder/Nagranie.wav",new HashSet<>(Arrays.asList("nagranie-bez-ciszy.wav"))).equals("nagranie-bez-ciszy-2.wav"))throw new AssertionError("collision");
  boolean held=false;try{WavTrimFollow068.prepareBytes(pcm(1,0,0,0));}catch(Exception e){held=true;}if(!held)throw new AssertionError("all-silent");
  System.out.println("PASS JVM WAV contextual copy parser, mono and stereo exact retained bytes, collision and all-silent hold");
 }
}
