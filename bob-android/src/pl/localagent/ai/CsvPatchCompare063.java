package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class CsvPatchCompare063{
 static final String BAD="Nie potwierdziłem porównania poprawki z CSV. Potrzebuję jednego prostego wzoru i zgodnych nagłówków. Nie zmieniłem plików.";
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:przetestuj|sprawdź|sprawdz|porównaj|porownaj)\\s+poprawk[ęe]\\s+z\\s+testami\\s+(?:z\\s+pliku\\s+)?([A-Za-z0-9_./-]{1,140}\\.csv)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static Boolean ok(FunctionProbe059.Function f,double[] row){try{return Math.abs(f.call(row)-row[row.length-1])<=1e-8;}catch(IOException|ArithmeticException e){return null;}}
 static String compare(String path,String old,String next,String csv)throws Exception{
  if(!FunctionProbe059.safe(path))throw new IOException(BAD);boolean gd=path.toLowerCase(Locale.ROOT).endsWith(".gd");
  FunctionProbe059.Function a=new FunctionProbe059.Function(old,gd),b=new FunctionProbe059.Function(next,gd);
  if(!a.name.equals(b.name)||!a.params.equals(b.params)||!a.types.equals(b.types)||!Objects.equals(a.ret,b.ret))throw new IOException(BAD);
  List<double[]> rows=CsvFunctionTests063.cases(csv,a.params);int before=0,after=0,improved=0,regress=0,uncertain=0;List<String> bad=new ArrayList<>();
  for(int i=0;i<rows.size();i++){Boolean x=ok(a,rows.get(i)),y=ok(b,rows.get(i));boolean bx=Boolean.TRUE.equals(x),by=Boolean.TRUE.equals(y);
   if(bx)before++;if(by)after++;if(x==null||y==null)uncertain++;if(!bx&&by)improved++;if(bx&&!by){regress++;bad.add(String.valueOf(i+2));}}
  String out="Testy poprawki "+path+": przed "+before+"/"+rows.size()+", po "+after+"/"+rows.size()+"; poprawione "+improved+"; regresje "+regress+"; niepotwierdzone "+uncertain+".";
  if(!bad.isEmpty())out+=" Regresje w rekordach "+String.join(", ",bad.subList(0,Math.min(10,bad.size())))+(bad.size()>10?" i dalszych.":".");
  if(regress>0||uncertain>0||after<rows.size())out+=" Nie zalecam zapisu na podstawie tych testów.";
  return out+" Sprawdziłem ten sam ograniczony wzór; nie uruchomiłem projektu ani nie zapisałem poprawki.";
 }
}
