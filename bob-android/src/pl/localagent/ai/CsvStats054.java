package pl.localagent.ai;
import java.math.*;
import java.util.*;
import java.util.regex.*;
/** Strict decimal CSV summary, no formula execution or file writes. */
final class CsvStats054{
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:podsumuj|policz|oblicz statystyki)\\s+kolumn(?:ę|e|y)\\s+([A-Za-z0-9_ąćęłńóśźż .-]{1,80})\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.csv)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(2),m.group(1).trim()}:null;
 }
 static final Pattern NUM=Pattern.compile("[+-]?[0-9]{1,12}(?:[.,][0-9]{1,8})?");
 static String show(BigDecimal d){return d.signum()==0?"0":d.stripTrailingZeros().toPlainString().replace('.',',');}
 static String report(String text,String column){
  int candidates=0;List<List<String>> rows=null;
  for(char sep:new char[]{',',';','\t'})try{List<List<String>> r=CsvCheck053.parse(text,sep);if(!r.isEmpty()&&r.get(0).size()>1){rows=r;candidates++;}}catch(IllegalArgumentException ignored){}
  if(candidates!=1)return "Nie potwierdziłem jednoznacznego separatora CSV. Nie obliczam statystyk.";
  List<String> header=rows.get(0);int idx=-1,found=0;
  for(int i=0;i<header.size();i++)if(header.get(i).trim().equalsIgnoreCase(column)){idx=i;found++;}
  if(found!=1)return "Nie potwierdziłem jednej kolumny o wskazanym nagłówku.";
  int count=0,empty=0,invalid=0,shape=0;BigDecimal total=BigDecimal.ZERO,low=null,high=null;
  for(int i=1;i<rows.size();i++){
   List<String> row=rows.get(i);if(row.size()!=header.size()){shape++;continue;}
   String cell=row.get(idx).trim();if(cell.isEmpty()){empty++;continue;}
   if(!NUM.matcher(cell).matches()){invalid++;continue;}
   BigDecimal v=new BigDecimal(cell.replace(',','.'));count++;total=total.add(v);
   if(low==null||v.compareTo(low)<0)low=v;if(high==null||v.compareTo(high)>0)high=v;
  }
  String answer="Kolumna "+column+": liczby "+count+", puste "+empty+", nieliczbowe "+invalid+", niezgodna liczba kolumn "+shape+".";
  if(count>0)answer+="\nSuma: "+show(total)+"; minimum: "+show(low)+"; maksimum: "+show(high)+"; średnia (do 6 miejsc): "+show(total.divide(BigDecimal.valueOf(count),6,RoundingMode.HALF_EVEN))+".";
  else answer+="\nBrak liczb do obliczenia.";
  if(empty>0||invalid>0||shape>0)answer+="\nWynik częściowy, tylko z poprawnych liczbowych rekordów.";
  return answer+"\nPrzecinek lub kropka to separator dziesiętny; nie rozpoznaję separatorów tysięcy. Nie wykonuję formuł ani nie zmieniam pliku.";
 }
}
