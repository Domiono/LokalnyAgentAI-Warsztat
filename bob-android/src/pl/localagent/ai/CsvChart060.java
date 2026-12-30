package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.text.Normalizer;
import java.math.*;
import android.graphics.Bitmap;

final class CsvChart060{
 static final String BAD="Nie przygotowałem wykresu. Wymagam jednoznacznego CSV UTF-8 (do 1000 rekordów), dwóch różnych kolumn, od 1 do 12 poprawnych grup i bez chronionych nagłówków.";
 static final Pattern SENSITIVE=Pattern.compile("(?iu)pass|haslo|hasło|token|secret|credential|private.key|api.key|pesel|pin|numer.karty");
 static final Map<Character,String> FONT=new HashMap<>();
 static{
  FONT.put('0',"0e11111315110e");
  FONT.put('1',"040c040404040e");
  FONT.put('2',"0e11010204081f");
  FONT.put('3',"1e010e0101110e");
  FONT.put('4',"02060a121f0202");
  FONT.put('5',"1f101e0101110e");
  FONT.put('6',"06101e1111110e");
  FONT.put('7',"1f010204080808");
  FONT.put('8',"0e11110e11110e");
  FONT.put('9',"0e11110f01020c");
  FONT.put('A',"0e11111f111111");
  FONT.put('B',"1e11111e11111e");
  FONT.put('C',"0e11101010110e");
  FONT.put('D',"1c12111111121c");
  FONT.put('E',"1f10101e10101f");
  FONT.put('F',"1f10101e101010");
  FONT.put('G',"0e11101711110e");
  FONT.put('H',"1111111f111111");
  FONT.put('I',"0e04040404040e");
  FONT.put('J',"0101010111110e");
  FONT.put('K',"11121418141211");
  FONT.put('L',"1010101010101f");
  FONT.put('M',"111b1515111111");
  FONT.put('N',"11191513111111");
  FONT.put('O',"0e11111111110e");
  FONT.put('P',"1e11111e101010");
  FONT.put('Q',"0e11111115120d");
  FONT.put('R',"1e11111e141211");
  FONT.put('S',"0f10100e01011e");
  FONT.put('T',"1f040404040404");
  FONT.put('U',"1111111111110e");
  FONT.put('V',"11111111110a04");
  FONT.put('W',"11111115151b11");
  FONT.put('X',"11110a040a1111");
  FONT.put('Y',"11110a04040404");
  FONT.put('Z',"1f01020408101f");
  FONT.put('-',"0000001f000000");
  FONT.put(',',"00000000040408");
  FONT.put('.',"00000000000004");
  FONT.put(':',"00040000040000");
  FONT.put('?',"0e110102040004");
  FONT.put(' ',"00000000000000");
 }
 static String[] request(String text){
  String head="[A-Za-z0-9_ąćęłńóśźż .-]{1,80}";
  Matcher m=Pattern.compile("(?iu)(?:zrób|zrob|utwórz|utworz|pokaż|pokaz)\\s+wykres\\s+(?:sum\\s+)?kolumn(?:ę|e|y)\\s+("+head+")\\s+(?:według|wedlug)\\s+kolumny\\s+("+head+")\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.csv)[?!]?").matcher(text.trim());
  return m.matches()?new String[]{m.group(3),m.group(1).trim(),m.group(2).trim()}:null;
 }
 static String abbreviated(String s,int n){
  String t=Normalizer.normalize(s.toUpperCase(Locale.ROOT).replace("Ł","L"),Normalizer.Form.NFKD).replaceAll("\\p{M}","");
  StringBuilder out=new StringBuilder();for(char c:t.toCharArray())out.append(FONT.containsKey(c)?c:'?');
  return out.length()<=n?out.toString():out.substring(0,n-1)+".";
 }
 static final class Painter{final int W=640,H;final int[] rgb;Painter(int n){H=52+34*n;rgb=new int[W*H];Arrays.fill(rgb,0xff161c22);}
  void box(int x,int y,int w,int h,int color){x=Math.max(0,x);y=Math.max(0,y);w=Math.min(w,W-x);h=Math.min(h,H-y);if(w<=0||h<=0)return;for(int row=y;row<y+h;row++)Arrays.fill(rgb,row*W+x,row*W+x+w,color);}
  void text(String s,int x,int y,int scale){for(int k=0;k<s.length();k++){String bits=FONT.getOrDefault(s.charAt(k),FONT.get('?'));for(int j=0;j<7;j++){int v=Integer.parseInt(bits.substring(2*j,2*j+2),16);for(int i=0;i<5;i++)if((v&(1<<(4-i)))!=0)box(x+(k*6+i)*scale,y+j*scale,scale,scale,0xffe5ecf0);}}}
  byte[] png()throws IOException{Bitmap b=Bitmap.createBitmap(rgb,W,H,Bitmap.Config.ARGB_8888);try{ByteArrayOutputStream o=new ByteArrayOutputStream();if(!b.compress(Bitmap.CompressFormat.PNG,100,o))throw new IOException(BAD);return o.toByteArray();}finally{b.recycle();}}
 }
 static final int LEFT=158,RIGHT=488;
 static int xp(BigDecimal x,BigDecimal min,BigDecimal span){return span.signum()==0?(LEFT+RIGHT)/2:LEFT+x.subtract(min).multiply(BigDecimal.valueOf(RIGHT-LEFT)).divide(span,0,RoundingMode.HALF_UP).intValue();}
 static final class Result{final byte[] png;final String answer;Result(byte[] p,String a){png=p;answer=a;}}
 static Result build(String raw,String value,String group)throws Exception{
  if(SENSITIVE.matcher(value).find()||SENSITIVE.matcher(group).find()||!ProjectReadPolicy.scrub(value).equals(value)||!ProjectReadPolicy.scrub(group).equals(group))throw new IOException(BAD);
  CsvGroup055.Details d=new CsvGroup055.Details();String answer=CsvGroup055.report(raw,value,group,d);
  if(d.groups==null||d.groups.isEmpty()||d.groups.size()>12)throw new IOException(BAD);
  List<String> names=new ArrayList<>(d.groups.keySet());names.sort((x,y)->{int cmp=d.groups.get(y).total.compareTo(d.groups.get(x).total);return cmp!=0?cmp:x.compareTo(y);});
  BigDecimal min=BigDecimal.ZERO,max=BigDecimal.ZERO;for(String n:names){BigDecimal v=d.groups.get(n).total;min=min.min(v);max=max.max(v);}BigDecimal span=max.subtract(min);
  Painter p=new Painter(names.size());int zero=xp(BigDecimal.ZERO,min,span);
  p.text(d.partial?"SUMY GRUP - CZESCIOWY":"SUMY GRUP",12,10,2);
  p.text(abbreviated(CsvStats054.show(min),20),span.signum()==0?zero-3:LEFT,29,1);if(max.compareTo(min)!=0){String label=abbreviated(CsvStats054.show(max),20);p.text(label,Math.max(LEFT,RIGHT-6*label.length()),29,1);}
  if(min.signum()<0&&max.signum()>0)p.text("0",zero-3,29,1);p.box(zero,42,1,p.H-48,0xff8c97a0);
  for(int i=0;i<names.size();i++){String name=names.get(i);BigDecimal v=d.groups.get(name).total;int y=43+i*34,end=xp(v,min,span);
   p.text(abbreviated(name,12),12,y+7,2);if(end!=zero)p.box(Math.min(end,zero),y+3,Math.abs(end-zero),22,v.signum()>0?0xff35bfa9:0xffe87475);else if(v.signum()!=0)p.box(v.signum()>0?zero:zero-1,y+3,1,22,v.signum()>0?0xff35bfa9:0xffe87475);else p.box(zero,y+8,2,12,0xffadb6bc);
   String label=abbreviated(CsvStats054.show(v),22);p.text(label,500,y+(label.length()<=11?7:10),label.length()<=11?2:1);p.box(12,y+32,616,1,0xff2f3941);
  }
  return new Result(p.png(),"Wykres słupkowy rzeczywistych sum. Wartości dodatnie po prawej od zera, ujemne po lewej. Etykiety na obrazie skrócone, pełne wartości poniżej.\n"+answer);
 }
}
