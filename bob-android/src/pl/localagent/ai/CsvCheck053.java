package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Strict bounded comma/semicolon/tab quoted records, counts only. */
final class CsvCheck053{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+(?:strukturę|strukture|kolumny|poprawność|poprawnosc)\\s+csv\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.csv)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static List<List<String>> parse(String text,char sep){
  if(text.startsWith("\ufeff"))text=text.substring(1);text=text.replace("\r\n","\n").replace("\r","\n");
  List<List<String>> rows=new ArrayList<>();List<String> row=new ArrayList<>();StringBuilder field=new StringBuilder();int state=0;
  for(int i=0;i<text.length();i++){char ch=text.charAt(i);
   if(state==2){if(ch=='"')state=3;else field.append(ch);}
   else if(state==3&&ch=='"'){field.append('"');state=2;}
   else if(ch==sep||ch=='\n'){row.add(field.toString());field.setLength(0);state=0;if(row.size()>128)throw new IllegalArgumentException();if(ch=='\n'){rows.add(row);row=new ArrayList<>();if(rows.size()>1001)throw new IllegalArgumentException();}}
   else if(ch=='"'&&state==0)state=2;
   else if(state==3||ch=='"')throw new IllegalArgumentException();
   else{field.append(ch);state=1;}
  }
  if(state==2)throw new IllegalArgumentException();
  if(!row.isEmpty()||field.length()>0||state!=0){row.add(field.toString());if(row.size()>128)throw new IllegalArgumentException();rows.add(row);if(rows.size()>1001)throw new IllegalArgumentException();}
  return rows;
 }
 static String report(String text){
  int count=0;char chosen=0;List<List<String>> rows=null;for(char sep:new char[]{',',';','\t'})try{List<List<String>> r=parse(text,sep);if(!r.isEmpty()&&r.get(0).size()>1){count++;chosen=sep;rows=r;}}catch(IllegalArgumentException ignored){}
  if(count!=1)return "Nie potwierdziłem jednoznacznego, poprawnego CSV z przecinkiem, średnikiem lub tabulatorem (limit 1000 rekordów i 128 kolumn). Nie zgaduję separatora.";
  List<String> header=rows.get(0);Set<String> seen=new HashSet<>();int width=header.size(),empty=0,dupes=0,bad=0;List<String> numbers=new ArrayList<>();
  for(String cell:header){String key=cell.trim().toLowerCase(Locale.ROOT);if(key.isEmpty())empty++;else if(!seen.add(key))dupes++;}
  for(int i=1;i<rows.size();i++)if(rows.get(i).size()!=width){bad++;if(numbers.size()<8)numbers.add(String.valueOf(i+1));}
  String name=chosen==','?"przecinek":chosen==';'?"średnik":"tabulator";
  return "CSV: separator "+name+"; kolumny "+width+"; rekordy danych "+(rows.size()-1)+"; puste nagłówki "+empty+"; powtórzone nagłówki "+dupes+"; rekordy o innej liczbie kolumn "+bad+"."+(bad>0?"\nNumery rekordów z niezgodną liczbą kolumn: "+String.join(", ",numbers)+(bad>8?" i dalsze":"")+".":"")+"\nPierwszy rekord traktuję jako nagłówek. Nie pokazuję wartości pól, nie wykonuję formuł i nie zmieniam pliku.";
 }
}
