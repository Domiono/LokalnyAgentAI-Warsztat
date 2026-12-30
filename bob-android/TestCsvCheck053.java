package pl.localagent.ai;
final class TestCsvCheck053{
 public static void main(String[] args){
  String r=CsvCheck053.report("\ufeffname;name;\r\n\"synthetic;one\";\"contains\nnewline\";value\r\nfoo;bar\r\n");
  for(String q:new String[]{"separator średnik","kolumny 3","rekordy danych 2","puste nagłówki 1","powtórzone nagłówki 1","innej liczbie kolumn 1","kolumn: 3."})if(!r.contains(q))throw new AssertionError(r);
  if(r.contains("synthetic")||r.contains("newline"))throw new AssertionError("values");
  for(String x:new String[]{"a;b,c\n1;2,3","a,b\n\"never closed","single"})if(!CsvCheck053.report(x).contains("Nie potwierdziłem"))throw new AssertionError(x);
  StringBuilder huge=new StringBuilder("a,b\n");for(int i=0;i<1001;i++)huge.append("x,y\n");if(!CsvCheck053.report(huge.toString()).contains("Nie potwierdziłem"))throw new AssertionError("limit");
  if(!CsvCheck053.report("a,b\n\"escaped \"\"quote\"\"\",1").contains("separator przecinek")||!CsvCheck053.report("a\tb\n1\t2").contains("separator tabulator"))throw new AssertionError("delimiters");
  System.out.println("PASS quoted CSV records, duplicates and missing header, mismatched widths, ambiguity/malformed/bound and no cell disclosure");
 }
}
