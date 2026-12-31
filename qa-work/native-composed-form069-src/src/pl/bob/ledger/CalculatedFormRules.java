package pl.bob.ledger;
import pl.bob.form.FormRules;
import pl.bob.calc.CalcRules;
import java.util.*;
/** Compose the unchanged typed record validator and decimal expression engine.
 No dynamic code, no user-defined behavior beyond the validated data schema. */
public final class CalculatedFormRules{
 public static List<String> row(List<String> input,List<String> types,List<Integer> bindings,List<String[]> ops){
  if(input==null||types==null||bindings==null||input.size()!=types.size()||types.isEmpty()||types.size()>7||bindings.isEmpty()||bindings.size()>6)throw new IllegalArgumentException("Nieprawidłowa konfiguracja formularza.");
  List<String> out=new ArrayList<>();for(int i=0;i<types.size();i++)out.add(FormRules.value(input.get(i),types.get(i)));
  List<String> values=new ArrayList<>();Set<Integer> used=new HashSet<>();
  for(Integer i:bindings){if(i==null||i<0||i>=types.size()||!types.get(i).equals("liczba")||!used.add(i))throw new IllegalArgumentException("Wzór musi wskazywać różne istniejące pola liczbowe.");values.add(out.get(i));}
  String result=FormRules.value(CalcRules.calculate(values,ops),"liczba");
  out.add(result);return out;
 }
 public static List<String> restore(List<String> stored,List<String> types,List<Integer> bindings,List<String[]> ops){
  if(stored.size()!=types.size()+1)throw new IllegalArgumentException();
  List<String> confirmed=row(stored.subList(0,types.size()),types,bindings,ops);
  if(!confirmed.equals(stored))throw new IllegalArgumentException("Zapisany wynik jest niezgodny ze wzorem.");
  return confirmed;
 }
 public static String csv(List<String> labels,List<String> types,String resultLabel,List<Integer> bindings,List<String[]> ops,List<List<String>> rows){
  List<String> allLabels=new ArrayList<>(labels),allTypes=new ArrayList<>(types);
  allLabels.add(resultLabel);allTypes.add("liczba");
  List<List<String>> checked=new ArrayList<>();for(List<String> row:rows)checked.add(restore(row,types,bindings,ops));
  return FormRules.csv(allLabels,allTypes,checked);
 }
}
