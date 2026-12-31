package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.math.*;
import org.json.*;
final class ChatTable065 {
 static final String BAD="Nie potwierdziłem poprawnej tabeli: jeden nagłówek, unikalne nazwy, pierwszy słupek to etykiety, reszta to liczby; wiersze muszą mieć tyle samo kolumn. Niczego nie oszacowałem.";
 static final String HOLD="Nie mam potwierdzonej tabeli w bieżącym kontekście. Wklej ją ponownie po „Dane do analizy:”.";
 static final String INVALID="[Nieprawidłowa tabela lokalna pominięta]",LABEL="[A-Za-z0-9ąćęłńóśźżĄĆĘŁŃÓŚŹŻ_ -]{1,60}";
 static class Cmd{String m,x,y;Cmd(String m,String x,String y){this.m=m;this.x=x;this.y=y;}}
 static Cmd request(String text){
  if(text==null)return null;Matcher m=Pattern.compile("(?isu)^dane do analizy:\\s*(.*)$").matcher(text.trim());if(m.matches())return new Cmd("import",m.group(1),null);
  m=Pattern.compile("(?iu)(?:podsumuj|policz statystyki) kolumn(?:ę|e) ("+LABEL+") z (?:wklejonej tabeli|wklejonych danych)[.!?]?").matcher(text.trim());if(m.matches())return new Cmd("summary",m.group(1).trim(),null);
  m=Pattern.compile("(?iu)por(?:ó|o)wnaj sumy kolumn ("+LABEL+") i ("+LABEL+") z wklejonej tabeli[.!?]?").matcher(text.trim());if(m.matches())return new Cmd("compare",m.group(1).trim(),m.group(2).trim());return null;
 }
 static class Data{ArrayList<String> header=new ArrayList<>(),labels=new ArrayList<>();ArrayList<ArrayList<ChatCalculator065.R>> values=new ArrayList<>();}
 static Data table(String text){
  if(!TextWorkshop065.valid(text))throw new IllegalArgumentException();
  if(text.contains(" | ")){if(text.contains("\n")||text.contains("\r"))throw new IllegalArgumentException();text=text.replace(" | ","\n");}
  List<List<String>> rows=null;int nc=0;for(char sep:new char[]{';','\t'})try{List<List<String>> found=CsvCheck053.parse(text,sep);if(!found.isEmpty()&&found.get(0).size()>1){rows=found;nc++;}}catch(IllegalArgumentException ignored){}
  if(nc!=1||rows==null||rows.size()<2||rows.size()>101||rows.get(0).size()<2||rows.get(0).size()>10)throw new IllegalArgumentException();
  Data d=new Data();Set<String> seen=new HashSet<>();for(String h:rows.get(0)){h=h.trim();if(!h.matches(LABEL)||!seen.add(NaturalChat.fold(h)))throw new IllegalArgumentException();d.header.add(h);}
  seen.clear();for(int i=1;i<rows.size();i++){List<String> r=rows.get(i);if(r.size()!=d.header.size()||!r.get(0).trim().matches(LABEL)||!seen.add(NaturalChat.fold(r.get(0))))throw new IllegalArgumentException();ArrayList<ChatCalculator065.R> v=new ArrayList<>();for(int j=1;j<r.size();j++)v.add(ChatCalculator065.number(r.get(j).trim()));d.values.add(v);d.labels.add(r.get(0).trim());}
  return d;
 }
 static Data retained(JSONArray h,JSONObject a)throws Exception{
  if(a==null||!"chat_table065".equals(a.optString("kind"))||!a.optString("digest065").matches("[a-f0-9]{64}"))return null;
  for(int i=h.length()-1;i>=Math.max(0,h.length()-40);i--){JSONObject r=h.optJSONObject(i);if(r==null)continue;if(r.optBoolean("context_reset",false))break;if(!"user".equals(r.optString("role")))continue;Cmd c=request(r.optString("content"));if(c!=null&&c.m.equals("import")&&TextWorkshop065.digest(c.x).equals(a.optString("digest065")))return table(c.x);}
  return null;
 }
 static int col(Data d,String label){if(label==null)return -1;for(int i=1;i<d.header.size();i++)if(NaturalChat.fold(d.header.get(i)).equals(NaturalChat.fold(label)))return i-1;return -1;}
 static int cmp(ChatCalculator065.R a,ChatCalculator065.R b){return a.n.multiply(b.d).compareTo(b.n.multiply(a.d));}
 static String report(Data d,Cmd c){
  int i=col(d,c.x),j=col(d,c.y),n=d.values.size();
  if(i<0||c.m.equals("compare")&&(j<0||i==j))return "Nie znalazłem jednej wskazanej kolumny liczbowej. Dostępne: "+String.join(", ",d.header.subList(1,d.header.size()))+".";
  ChatCalculator065.R total=ChatCalculator065.number("0"),other=total,min=d.values.get(0).get(i),max=min;
  for(ArrayList<ChatCalculator065.R> v:d.values){ChatCalculator065.R x=v.get(i);total=total.op("+",x);if(cmp(x,min)<0)min=x;if(cmp(x,max)>0)max=x;if(j>=0)other=other.op("+",v.get(j));}
  if(c.m.equals("summary"))return "Kolumna "+d.header.get(i+1)+": "+n+" pełnych rekordów. Suma: "+total.fmt()+"; średnia: "+total.op("/",ChatCalculator065.number(Integer.toString(n))).fmt()+"; minimum: "+min.fmt()+"; maksimum: "+max.fmt()+". Wyłącznie wklejone dane, obliczenie lokalne.";
  return "Suma "+d.header.get(i+1)+": "+total.fmt()+"; suma "+d.header.get(j+1)+": "+other.fmt()+"; różnica pierwszej minus druga: "+total.op("-",other).fmt()+". Na podstawie tych samych "+n+" pełnych rekordów, bez innych danych.";
 }
 static TextWorkshop065.Result apply(JSONArray h,JSONObject a,Cmd c)throws Exception{
  if(c.m.equals("import")){
   Data d=table(c.x);return new TextWorkshop065.Result("Potwierdziłem lokalną tabelę: "+d.values.size()+" pełnych rekordów, kolumny liczbowe: "+String.join(", ",d.header.subList(1,d.header.size()))+". Napisz np. „Podsumuj kolumnę "+d.header.get(1)+" z wklejonej tabeli”. Tabela pozostaje w historii lokalnej.",new JSONObject().put("kind","chat_table065").put("digest065",TextWorkshop065.digest(c.x)));
  }
  Data d=retained(h,a);return d==null?new TextWorkshop065.Result(HOLD,null):new TextWorkshop065.Result(report(d,c),new JSONObject().put("kind","chat_table065").put("digest065",a.getString("digest065")));
 }
}
