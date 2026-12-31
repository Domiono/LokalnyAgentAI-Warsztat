package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class CsvLearning063{
 static final String BAD="Nie zapisałem testów CSV. Wybierz 1–12 liczbowych przykładów z nagłówkami argumentów funkcji oraz expected/wynik. Kod i pamięć bez zmian.";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:zapamiętaj|zapamietaj|zapisz|zaimportuj)\\s+testy\\s+(?:funkcji\\s+)?w\\s+pliku\\s+([A-Za-z0-9_./-]{1,140}\\.(?:py|gd))\\s+z\\s+pliku\\s+([A-Za-z0-9_./-]{1,140}\\.csv)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static ExampleMemory059.Result apply(String raw,String project,String path,String source,String csv)throws Exception{
  if(!FunctionProbe059.safe(path))throw new IOException(BAD);
  FunctionProbe059.Function f=new FunctionProbe059.Function(source,path.toLowerCase(Locale.ROOT).endsWith(".gd"));List<double[]> rows=CsvFunctionTests063.cases(csv,f.params);if(rows.size()>12)throw new IOException(BAD);
  ExampleMemory059.Request req=new ExampleMemory059.Request("save",path,rows.toArray(new double[0][]));return ExampleMemory059.apply(raw,project,req,path,source);
 }
}
