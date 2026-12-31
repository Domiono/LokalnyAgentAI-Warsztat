package pl.localagent.ai;
import java.io.IOException;
import java.util.*;
/** Public text/csv and TSV captured as inert bounded table cells, using strict existing parser. */
final class PublicCsv065{
 static final class Result{
  final VisibleEvidence.TableCapture table;final String summary;
  Result(VisibleEvidence.TableCapture table,String summary){this.table=table;this.summary=summary;}
 }
 static Result visible(String text,boolean tsv)throws IOException{
  if(text==null||text.length()>80000)throw new IOException("Publiczny CSV przekracza limit odczytu.");
  List<List<String>> rows=null;char chosen=0;int candidates=0;
  for(char sep:tsv?new char[]{'\t'}:new char[]{',',';','\t'}){
   try{
    List<List<String>> r=CsvCheck053.parse(text,sep);if(r.size()<2||r.get(0).size()<2)continue;
    int width=r.get(0).size();boolean regular=true;for(List<String> cell:r)if(cell.size()!=width){regular=false;break;}if(!regular)continue;
    rows=r;chosen=sep;candidates++;
   }catch(IllegalArgumentException ignored){}
  }
  if(candidates!=1||rows==null)throw new IOException("Nie potwierdziłem jednoznacznego, prostokątnego publicznego CSV.");
  int width=rows.get(0).size();boolean limited=rows.size()>8||width>6;List<List<String>> sample=new ArrayList<>();
  for(int i=0;i<Math.min(8,rows.size());i++){List<String> r=new ArrayList<>();for(int j=0;j<Math.min(6,width);j++){String v=rows.get(i).get(j).replaceAll("[\\s\\p{Z}]+"," ").trim();if(v.length()>80)limited=true;r.add(v.substring(0,Math.min(80,v.length())));}sample.add(r);}
  String name=chosen==','?"przecinek":chosen==';'?"średnik":"tabulator";
  String summary="Publiczny CSV: "+(rows.size()-1)+" rekordów danych, "+width+" kolumn; separator "+name+". Pierwszy rekord traktuję jako nagłówek. "+(limited?"Zapisana tabela to ograniczona próbka, nie pełny plik. ":"Zapisana tabela obejmuje wszystkie odczytane wiersze i kolumny. ")+"Napisz „Pokaż tabele z tej strony”. Odstępy w komórkach są znormalizowane; formuł nie wykonuję.";
  return new Result(new VisibleEvidence.TableCapture(Collections.singletonList(sample),0,limited),summary);
 }
}
