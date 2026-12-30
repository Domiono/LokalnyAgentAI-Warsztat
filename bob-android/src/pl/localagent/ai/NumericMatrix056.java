package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class NumericMatrix056{
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:przetestuj|sprawdź|sprawdz)\\s+funkcj(?:ę|e)\\s+([A-Za-z_][A-Za-z0-9_]{0,79})\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.(?:py|gd))\\s+(?:według|wedlug|z)\\s+(?:testów\\s+|testow\\s+)?(?:pliku\\s+)?([A-Za-z0-9_./-]{1,160}\\.csv)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3)}:null;}
 static List<double[]> table(String text)throws Exception{
  List<List<List<String>>> choices=new ArrayList<>();
  for(char sep:new char[]{',',';','\t'})try{
   List<List<String>> r=CsvCheck053.parse(text,sep);if(r.size()<2||r.size()>21||r.get(0).size()<2||r.get(0).size()>5)continue;
   List<String> expected=new ArrayList<>();for(int i=1;i<r.get(0).size();i++)expected.add("arg"+i);expected.add("expected");
   if(r.get(0).equals(expected))choices.add(r);
  }catch(IllegalArgumentException ignored){}
  if(choices.size()!=1)throw new IOException("header");
  List<List<String>> chosen=choices.get(0);List<double[]> out=new ArrayList<>();
  for(int i=1;i<chosen.size();i++){
   List<String> row=chosen.get(i);if(row.size()!=chosen.get(0).size())throw new IOException("width");
   double[] vals=new double[row.size()];for(int j=0;j<row.size();j++){
    String v=row.get(j).trim();if(v.length()>30||!v.matches("-?\\d+(?:[.,]\\d+)?"))throw new IOException("number");
    double x=Double.parseDouble(v.replace(',','.'));if(!Double.isFinite(x)||Math.abs(x)>1e9)throw new IOException("bound");vals[j]=x;
   }out.add(vals);
  }return out;
 }
 static String report(String source,String text,String fn,String path)throws Exception{
  List<double[]> rows=table(text);int ok=0,bad=0,unknown=0,index=1;List<String> details=new ArrayList<>();
  for(double[] row:rows){
   index++;double want=row[row.length-1];double[] args=Arrays.copyOf(row,row.length-1);Double value=NumericSample052.evaluate(source,new NumericSample052.Request(fn,path,args,want));
   if(value==null){unknown++;details.add("• rekord "+index+": niepotwierdzony");}
   else if(SafeMathCheck.close(value,want))ok++;
   else{bad++;details.add(String.format(Locale.ROOT,"• rekord %d: wynik %.9g, oczekiwany %.9g",index,value,want));}
  }
  String out="Testy z CSV: "+rows.size()+"; zgodne "+ok+", niezgodne "+bad+", niepotwierdzone "+unknown+".";
  if(!details.isEmpty())out+="\n"+String.join("\n",details.subList(0,Math.min(8,details.size())));if(details.size()>8)out+="\nLista skrócona.";
  return out+"\nJedna odczytana wersja funkcji; tylko obsługiwany prosty return arytmetyczny. Nie uruchomiłem kodu ani formuł i nie zmieniłem plików.";
 }
}
