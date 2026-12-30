package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class CsvKeys057{
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+(?:powtórzenia|powtorzenia|duplikaty)\\s+w\\s+kolumnie\\s+([A-Za-z0-9_ąćęłńóśźż .-]{1,80})\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.csv)[?!]?").matcher(text.trim());
  return m.matches()?new String[]{m.group(2),m.group(1).trim()}:null;
 }
 static String report(String text,String key){
  int candidates=0;List<List<String>> rows=null;
  for(char sep:new char[]{',',';','\t'})try{List<List<String>> r=CsvCheck053.parse(text,sep);if(!r.isEmpty()&&r.get(0).size()>1){rows=r;candidates++;}}catch(IllegalArgumentException ignored){}
  if(candidates!=1)return "Nie potwierdziłem jednoznacznego separatora CSV. Nie sprawdzam duplikatów.";
  List<String> header=rows.get(0);int ix=-1,found=0;
  for(int i=0;i<header.size();i++)if(header.get(i).replaceAll("^[ \\t\\n\\r\\x0B\\f]+|[ \\t\\n\\r\\x0B\\f]+$","").toLowerCase(Locale.ROOT).equals(key.toLowerCase(Locale.ROOT))){ix=i;found++;}
  if(found!=1)return "Wymagany jeden jednoznaczny nagłówek kolumny.";
  Map<String,List<Integer>> groups=new LinkedHashMap<>();int empty=0,shape=0;
  for(int i=1;i<rows.size();i++){
   List<String> r=rows.get(i);if(r.size()!=header.size()){shape++;continue;}
   String cell=r.get(ix);if(cell.matches("[ \\t\\n\\r\\x0B\\f]*")){empty++;continue;}groups.computeIfAbsent(cell,k->new ArrayList<>()).add(i+1);
  }
  int repeats=0,records=0,excess=0;StringBuilder detail=new StringBuilder();
  for(List<Integer> v:groups.values())if(v.size()>1){
   repeats++;records+=v.size();excess+=v.size()-1;
   if(repeats<=8){detail.append("\n• Numery rekordów: ");for(int j=0;j<Math.min(10,v.size());j++){if(j>0)detail.append(", ");detail.append(v.get(j));}if(v.size()>10)detail.append(" i dalsze");detail.append(".");}
  }
  return "CSV: grupy powtórzeń "+repeats+", rekordy w grupach "+records+", nadmiarowe rekordy "+excess+". Puste klucze "+empty+", zły układ "+shape+"."+detail+(repeats>8?"\nPokazano pierwsze 8 grup.":"")+(empty>0||shape>0?"\nWynik częściowy, pominięto puste lub nieprawidłowe rekordy.":"")+"\nNumeruję rekordy z nagłówkiem jako 1 (nie linie tekstu). Porównuję dokładne wartości, rozróżniam wielkość liter i spacje. Nie pokazuję pól, nie wykonuję formuł i nie zmieniam pliku.";
 }
}
