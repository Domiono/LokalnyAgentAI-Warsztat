package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class CsvMatch057{
 static String[] request(String text){
  String p="([A-Za-z0-9_./-]{1,160}\\.csv)";
  Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj)\\s+klucze\\s+kolumny\\s+([A-Za-z0-9_ąćęłńóśźż .-]{1,80})\\s+w\\s+plikach\\s+"+p+"\\s+(?:i|oraz)\\s+"+p+"[?!]?").matcher(text.trim());
  return m.matches()?new String[]{m.group(2),m.group(3),m.group(1).trim()}:null;
 }
 static final class Inventory{
  final Map<String,List<Integer>> keys=new LinkedHashMap<>();int blank=0,bad=0;
  long repeated(){return keys.values().stream().filter(v->v.size()>1).count();}
 }
 static Inventory inventory(String text,String key){
  int candidates=0;List<List<String>> rows=null;
  for(char sep:new char[]{',',';','\t'})try{List<List<String>> r=CsvCheck053.parse(text,sep);if(!r.isEmpty()&&r.get(0).size()>1){rows=r;candidates++;}}catch(IllegalArgumentException ignored){}
  if(candidates!=1)throw new IllegalArgumentException("separator");
  List<String> header=rows.get(0);int ix=-1,found=0;
  for(int i=0;i<header.size();i++)if(header.get(i).replaceAll("^[ \\t\\n\\r\\x0B\\f]+|[ \\t\\n\\r\\x0B\\f]+$","").toLowerCase(Locale.ROOT).equals(key.toLowerCase(Locale.ROOT))){ix=i;found++;}
  if(found!=1)throw new IllegalArgumentException("header");
  Inventory out=new Inventory();
  for(int i=1;i<rows.size();i++){List<String> r=rows.get(i);if(r.size()!=header.size()){out.bad++;continue;}
   String cell=r.get(ix);if(cell.matches("[ \\t\\n\\r\\x0B\\f]*")){out.blank++;continue;}out.keys.computeIfAbsent(cell,k->new ArrayList<>()).add(i+1);
  }return out;
 }
 static String detail(String label,Inventory x,Inventory y){
  List<Integer> ids=new ArrayList<>();for(Map.Entry<String,List<Integer>> e:x.keys.entrySet())if(!y.keys.containsKey(e.getKey()))ids.addAll(e.getValue());
  if(ids.isEmpty())return "";Collections.sort(ids);StringBuilder s=new StringBuilder("\n• "+label+" — numery rekordów: ");
  for(int i=0;i<Math.min(12,ids.size());i++){if(i>0)s.append(", ");s.append(ids.get(i));}if(ids.size()>12)s.append(" i dalsze");return s.append(".").toString();
 }
 static String report(String a,String b,String key){
  Inventory x=inventory(a,key),y=inventory(b,key);int common=0;for(String k:x.keys.keySet())if(y.keys.containsKey(k))common++;
  return "Porównanie kluczy CSV: wspólne "+common+", tylko pierwszy "+(x.keys.size()-common)+", tylko drugi "+(y.keys.size()-common)+".\nPierwszy: unikalne klucze "+x.keys.size()+", powtórzone grupy "+x.repeated()+", puste "+x.blank+", zły układ "+x.bad+". Drugi: unikalne klucze "+y.keys.size()+", powtórzone grupy "+y.repeated()+", puste "+y.blank+", zły układ "+y.bad+"."+detail("tylko pierwszy",x,y)+detail("tylko drugi",y,x)+(x.blank+x.bad+y.blank+y.bad>0?"\nWynik częściowy, pominięto puste lub nieprawidłowe rekordy.":"")+"\nPorównuję dokładne klucze (wielkość liter i spacje), liczby dotyczą różnych wartości, nie liczby wierszy. Numeruję rekordy z nagłówkiem jako 1. Nie pokazuję pól, nie łączę ani nie zmieniam plików.";
 }
}
