package pl.bob.form;
import java.time.LocalDate;
import java.util.*;
/** Pure bounded validation shared by Android activity and synthetic JVM QA. */
public final class FormRules{
 public static final int LIMIT=1000;
 public static String value(String v,String type){
  if(v==null)throw new IllegalArgumentException("Uzupełnij wszystkie pola.");v=v.trim();
  if(v.isEmpty()||v.length()>200||v.indexOf(0)>=0)throw new IllegalArgumentException("Uzupełnij wszystkie pola.");
  if(type.equals("liczba")){
   v=v.replace(',','.');if(!v.matches("-?[0-9]{1,12}(?:\\.[0-9]{1,6})?"))throw new IllegalArgumentException("Wpisz poprawną liczbę.");
  }else if(type.equals("data")){
   try{if(!v.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")||!LocalDate.parse(v).toString().equals(v))throw new Exception();}
   catch(Exception e){throw new IllegalArgumentException("Wybierz prawidłową datę (RRRR-MM-DD).");}
  }else if(!type.equals("tekst"))throw new IllegalArgumentException("Nieznany typ pola.");
  return v;
 }
 static String cell(String v,boolean numeric){
  if(!numeric&&!v.isEmpty()&&"=+@-\t\r\n".indexOf(v.charAt(0))>=0)v="'"+v;
  return "\""+v.replace("\"","\"\"")+"\"";
 }
 public static String csv(List<String> labels,List<String> types,List<List<String>> rows){
  if(labels.size()!=types.size()||labels.isEmpty()||labels.size()>8||rows.size()>LIMIT)throw new IllegalArgumentException();
  StringBuilder out=new StringBuilder("\ufeff");
  for(int j=0;j<labels.size();j++){if(j>0)out.append(';');out.append(cell(labels.get(j),false));}out.append("\r\n");
  for(List<String> row:rows){if(row.size()!=labels.size())throw new IllegalArgumentException();for(int j=0;j<row.size();j++){if(j>0)out.append(';');String v=value(row.get(j),types.get(j));out.append(cell(v,types.get(j).equals("liczba")));}out.append("\r\n");}
  return out.toString();
 }
}
