package pl.localagent.ai;
import java.math.*;
import java.util.*;
import java.util.regex.*;
/** Exact bounded grouped CSV sums, no inference or writes. */
final class CsvGroup055 {
 static String[] request(String text){
  String head="[A-Za-z0-9_ąćęłńóśźż .-]{1,80}";
  Matcher m=Pattern.compile("(?iu)(?:podsumuj|zsumuj)\\s+kolumn(?:ę|e|y)\\s+("+head+")\\s+(?:według|wedlug)\\s+kolumny\\s+("+head+")\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.csv)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(3),m.group(1).trim(),m.group(2).trim()}:null;
 }
 static final class Agg{int n=0;BigDecimal total=BigDecimal.ZERO;}
 static final class Details{Map<String,Agg> groups;boolean partial;}
 static String report(String text,String value,String group){return report(text,value,group,null);}
 static String report(String text,String value,String group,Details details){
  int candidates=0;List<List<String>> rows=null;
  for(char sep:new char[]{',',';','\t'})try{List<List<String>> r=CsvCheck053.parse(text,sep);if(!r.isEmpty()&&r.get(0).size()>1){rows=r;candidates++;}}catch(IllegalArgumentException ignored){}
  if(candidates!=1)return "Nie potwierdziłem jednoznacznego separatora CSV. Nie obliczam sum grup.";
  List<String> header=rows.get(0);int idx=-1,gidx=-1,found=0,gfound=0;
  for(int i=0;i<header.size();i++){String name=header.get(i).trim();if(name.equalsIgnoreCase(value)){idx=i;found++;}if(name.equalsIgnoreCase(group)){gidx=i;gfound++;}}
  if(found!=1||gfound!=1||idx==gidx)return "Wymagane dwa różne, jednoznaczne nagłówki kolumn.";
  if(Pattern.compile("(?iu)pass|haslo|hasło|token|secret|credential|private.key|api.key|pesel|pin|numer.karty").matcher(group).find())return "Nie grupuję danych według chronionego nagłówka.";
  Map<String,Agg> groups=new HashMap<>();int count=0,empty=0,invalid=0,badGroup=0,shape=0;BigDecimal total=BigDecimal.ZERO;
  for(int i=1;i<rows.size();i++){
   List<String> row=rows.get(i);if(row.size()!=header.size()){shape++;continue;}
   String name=row.get(gidx).trim(),cell=row.get(idx).trim();
   if(name.isEmpty()||name.length()>80||Pattern.compile("[\\p{Cc}\\p{Cf}]").matcher(name).find()||"=+-@".indexOf(name.charAt(0))>=0||!ProjectReadPolicy.scrub(name).equals(name)){badGroup++;continue;}
   if(cell.isEmpty()){empty++;continue;}if(!CsvStats054.NUM.matcher(cell).matches()){invalid++;continue;}
   BigDecimal amount=new BigDecimal(cell.replace(',','.'));Agg v=groups.computeIfAbsent(name,k->new Agg());v.n++;v.total=v.total.add(amount);count++;total=total.add(amount);
  }
  if(details!=null){details.groups=groups;details.partial=empty>0||invalid>0||badGroup>0||shape>0;}
  String answer="Sumy kolumny "+value+" według "+group+": "+groups.size()+" grup, "+count+" poprawnych rekordów; razem "+CsvStats054.show(total)+".";
  List<String> names=new ArrayList<>(groups.keySet());names.sort((x,y)->{int cmp=groups.get(y).total.compareTo(groups.get(x).total);return cmp!=0?cmp:x.compareTo(y);});
  for(String name:names.subList(0,Math.min(12,names.size()))){Agg g=groups.get(name);answer+="\n• "+name+": "+CsvStats054.show(g.total)+" ("+g.n+" rekordów)";}
  if(names.size()>12)answer+="\nPokazano 12 grup o największych sumach; suma razem obejmuje wszystkie.";
  answer+="\nPominięte: puste wartości "+empty+", nieliczbowe "+invalid+", brak/nieobsługiwana nazwa grupy "+badGroup+", zły układ "+shape+".";
  if(empty>0||invalid>0||badGroup>0||shape>0)answer+=" Wynik częściowy.";
  return answer+"\nGrupy według dokładnej nazwy po usunięciu skrajnych spacji, liczby dziesiętne, bez wykonywania formuł i zmian pliku.";
 }
}
