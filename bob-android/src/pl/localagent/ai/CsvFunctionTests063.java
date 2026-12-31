package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class CsvFunctionTests063{
 static final String BAD="Nie potwierdziłem testów CSV. Wymagam jednego prostego return w .py/.gd, nagłówki zgodne z argumentami funkcji oraz expected lub wynik, 1–100 liczbowych wierszy. Nie uruchamiam projektu.";
 static String[] request(String t){
  Matcher m=Pattern.compile("(?iu)(?:przetestuj|sprawdź|sprawdz)\\s+funkcj[ęe]\\s+w\\s+pliku\\s+("+FunctionProbe059.PATH+")\\s+z\\s+testami\\s+(?:z\\s+pliku\\s+)?([A-Za-z0-9_./-]{1,140}\\.csv)[?!]?").matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;
 }
 static List<double[]> cases(String text,List<String> params)throws Exception{
  if(text.length()>80000)throw new IOException(BAD);
  List<String> h1=new ArrayList<>(params),h2=new ArrayList<>(params);h1.add("expected");h2.add("wynik");List<List<double[]>> valid=new ArrayList<>();
  for(char sep:new char[]{',',';','\t'})try{List<List<String>> rows=CsvCheck053.parse(text,sep);if(rows.size()<2||rows.size()>101||!rows.get(0).equals(h1)&&!rows.get(0).equals(h2))continue;List<double[]> out=new ArrayList<>();boolean good=true;
   for(int i=1;i<rows.size();i++){List<String> row=rows.get(i);if(row.size()!=params.size()+1){good=false;break;}double[] values=new double[row.size()];for(int j=0;j<row.size();j++){String x=row.get(j).trim();if(!x.matches("-?[0-9]{1,8}(?:[.,][0-9]{1,6})?")){good=false;break;}values[j]=Double.parseDouble(x.replace(',','.'));}if(!good)break;out.add(values);}
   if(good)valid.add(out);
  }catch(IllegalArgumentException e){continue;}
  if(valid.size()!=1)throw new IOException(BAD);return valid.get(0);
 }
 static String report(String path,String source,String csv)throws Exception{
  if(!FunctionProbe059.safe(path))throw new IOException(BAD);FunctionProbe059.Function f=new FunctionProbe059.Function(source,path.toLowerCase(Locale.ROOT).endsWith(".gd"));List<double[]> rows=cases(csv,f.params);int good=0,wrong=0,zero=0,unknown=0;List<String> issues=new ArrayList<>();
  for(int i=0;i<rows.size();i++){double[] row=rows.get(i);try{double got=f.call(row),expected=row[row.length-1];if(Math.abs(got-expected)<=1e-8)good++;else{wrong++;issues.add("Rekord "+(i+2)+": wynik "+FunctionProbe059.fmt(got)+", oczekiwano "+FunctionProbe059.fmt(expected)+".");}}
   catch(FunctionProbe059.ZeroDivisor e){zero++;issues.add("Rekord "+(i+2)+": dzielenie przez zero.");}
   catch(IOException|ArithmeticException e){unknown++;issues.add("Rekord "+(i+2)+": niepotwierdzony wynik.");}}
  StringBuilder out=new StringBuilder("Testy CSV wyrażenia return: "+good+"/"+rows.size()+" zaliczone; błędne wyniki "+wrong+"; dzielenie przez zero "+zero+"; niepotwierdzone "+unknown+".");
  for(String row:issues.subList(0,Math.min(10,issues.size())))out.append("\n").append(row);
  if(issues.size()>10)out.append("\nPokazuję pierwszych 10 niezaliczonych rekordów.");
  return out.append("\nTo test ograniczonego wzoru liczbowego, nie wykonanie całej funkcji ani projektu. Nie zmieniłem plików i nie zapisałem historii testów.").toString();
 }
}
