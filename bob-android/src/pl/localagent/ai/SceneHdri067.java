package pl.localagent.ai;
import java.io.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;

final class SceneHdri067 {
 static final int CAP=4*1024*1024;
 static final String BAD="Nie przygotowałem oświetlenia HDRI. Wymagam lokalnej mapy Radiance RGBE (.hdr), orientacji -Y +X, proporcji 2:1, do 1024×512 px i 4 MiB, standardowych skompresowanych wierszy RLE.";
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int[] check(byte[] raw)throws Exception{
  need(raw.length>=30&&raw.length<=CAP);int split=-1;for(int i=0;i<Math.min(4096,raw.length-1);i++)if(raw[i]==10&&raw[i+1]==10){split=i;break;}need(split>=0);
  for(int i=0;i<split;i++){int v=raw[i]&255;need(v==10||v>=32&&v<=126);}
  String[] lines=new String(raw,0,split,StandardCharsets.US_ASCII).split("\n",-1);
  need(lines[0].equals("#?RADIANCE")||lines[0].equals("#?RGBE"));int fmt=0;
  for(int i=1;i<lines.length;i++){String line=lines[i];need(line.length()<=256);if(line.equals("FORMAT=32-bit_rle_rgbe"))fmt++;else need(line.startsWith("#")||line.startsWith("SOFTWARE="));}
  need(fmt==1);int end=-1;for(int i=split+2;i<Math.min(raw.length,split+100);i++)if(raw[i]==10){end=i;break;}need(end>=0);
  Matcher m=Pattern.compile("-Y ([0-9]{1,4}) \\+X ([0-9]{1,4})").matcher(new String(raw,split+2,end-split-2,StandardCharsets.US_ASCII));need(m.matches());
  int h=Integer.parseInt(m.group(1)),w=Integer.parseInt(m.group(2));need(h>=4&&h<=512&&w==h*2&&w>=8);
  int pos=end+1;boolean lit=false;
  for(int y=0;y<h;y++){need(pos+4<=raw.length&&(raw[pos]&255)==2&&(raw[pos+1]&255)==2&&(raw[pos+2]&255)==w>>8&&(raw[pos+3]&255)==(w&255));pos+=4;
   for(int c=0;c<4;c++){int used=0;while(used<w){need(pos<raw.length);int count=raw[pos++]&255;need(count!=0);if(count>128){count-=128;need(pos<raw.length);int v=raw[pos++]&255;if(c==3)need(v<=150);else lit|=v!=0;}else{need(pos+count<=raw.length);for(int j=0;j<count;j++){int v=raw[pos++]&255;if(c==3)need(v<=150);else lit|=v!=0;}}used+=count;need(used<=w);}}
  }
  need(pos==raw.length&&lit);return new int[]{w,h};
 }
}
