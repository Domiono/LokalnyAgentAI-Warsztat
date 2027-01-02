package pl.localagent.ai;
import android.app.*;import android.widget.*;import android.view.*;import java.util.*;import org.json.*;
final class DocumentManualDialog071{
 interface Done{void accept(JSONObject graph);}
 final Activity a;final LinearLayout box,rows;final EditText title;final List<Input> inputs=new ArrayList<>();final List<Op> operations=new ArrayList<>();final List<Out> outputs=new ArrayList<>();
 final String[] formats={"docx","text","csv"},ops={"lines","filter_lines","where","columns","take","count","join","merge_equal"};
 final String[] fmtLabels={"DOCX","TXT","CSV"},opLabels={"Podziel na wiersze","Filtruj wiersze","Filtruj tabelę","Wybierz kolumny","Weź pierwsze","Policz pozycje","Połącz wiersze","Połącz dwa CSV według klucza"};
 DocumentManualDialog071(Activity a,Done done){
  this.a=a;ScrollView scroll=new ScrollView(a);box=new LinearLayout(a);box.setOrientation(1);scroll.addView(box);title=edit(box,"Nazwa programu dokumentów");
  label(box,"Dodaj wejścia, kroki i wyniki. Każdy krok odwołuje się do wcześniejszego wejścia lub kroku. Dokumentów nie wczytuję tutaj.");
  rows=new LinearLayout(a);rows.setOrientation(1);box.addView(rows);button(box,"Dodaj dokument",()->addInput());button(box,"Dodaj krok",()->addOp());button(box,"Dodaj wynik",()->addOut());button(box,"Usuń ostatni element",()->remove());addInput();
  AlertDialog d=new AlertDialog.Builder(a).setTitle("Pola i kroki dokumentów (bez kodu)").setView(scroll).setNegativeButton("Anuluj",null).setPositiveButton("Pokaż plan",null).create();
  d.setOnShowListener(v->d.getButton(-1).setOnClickListener(w->{try{JSONObject g=graph();d.dismiss();done.accept(g);}catch(Exception e){Toast.makeText(a,"Sprawdź połączenia, typy, nazwy, filtry i wyniki. Każdy krok musi prowadzić do wyniku.",Toast.LENGTH_LONG).show();}}));d.show();
 }
 void label(LinearLayout p,String text){TextView t=new TextView(a);t.setText(text);p.addView(t);}
 EditText edit(LinearLayout p,String hint){EditText e=new EditText(a);e.setHint(hint);e.setContentDescription(hint);e.setSingleLine(true);p.addView(e);return e;}
 Button button(LinearLayout p,String text,Runnable run){Button b=new Button(a);b.setText(text);b.setOnClickListener(v->run.run());p.addView(b);return b;}
 Spinner spinner(LinearLayout p,String name,String[] opts){label(p,name);Spinner s=new Spinner(a);s.setContentDescription(name);s.setAdapter(new ArrayAdapter<String>(a,android.R.layout.simple_spinner_dropdown_item,opts));p.addView(s);return s;}
 LinearLayout panel(String heading){LinearLayout l=new LinearLayout(a);l.setOrientation(1);label(l,heading);rows.addView(l);return l;}
 void visible(View v,boolean yes){v.setVisibility(yes?View.VISIBLE:View.GONE);}
 void onSelect(Spinner s,Runnable run){s.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){public void onItemSelected(AdapterView<?> p,View v,int j,long id){run.run();}public void onNothingSelected(AdapterView<?> p){}});run.run();}
 final class Input{
  LinearLayout p,sepBox;EditText name;Spinner format,sep;
  Input(int i){p=panel("Wejście "+i);name=edit(p,"Nazwa dokumentu "+i);format=spinner(p,"Format dokumentu "+i,fmtLabels);sepBox=new LinearLayout(a);sepBox.setOrientation(1);p.addView(sepBox);sep=spinner(sepBox,"Separator CSV "+i,new String[]{"Przecinek","Średnik","Tabulator"});onSelect(format,()->visible(sepBox,format.getSelectedItemPosition()==2));}
  JSONObject value()throws Exception{String f=formats[format.getSelectedItemPosition()];JSONObject j=new JSONObject().put("label",name.getText().toString()).put("format",f);if("csv".equals(f))j.put("separator",new String[]{"comma","semicolon","tab"}[sep.getSelectedItemPosition()]);return j;}
 }
 String[] refs(){ArrayList<String> r=new ArrayList<>();for(int i=1;i<=inputs.size();i++)r.add("f"+i+" · dokument "+i);for(int i=1;i<=operations.size();i++)r.add("r"+i+" · krok "+i);return r.toArray(new String[0]);}
 String ref(Spinner s){return s.getSelectedItem().toString().split(" · ",2)[0];}
 final class Op{
  LinearLayout p,unary,filter,where,cols,limitBox,joinBox,mergeBox;Spinner input,op,match,join,left,right;EditText literal,column,columns,limit,leftKey,rightKey,leftCols,rightCols;CheckBox caseSensitive;
  Op(int i){p=panel("Krok "+i);unary=new LinearLayout(a);unary.setOrientation(1);p.addView(unary);input=spinner(unary,"Źródło kroku "+i,refs());op=spinner(p,"Działanie kroku "+i,opLabels);
   filter=new LinearLayout(a);filter.setOrientation(1);p.addView(filter);literal=edit(filter,"Szukany tekst "+i);match=spinner(filter,"Porównanie "+i,new String[]{"Zawiera","Równa się"});caseSensitive=new CheckBox(a);caseSensitive.setText("Rozróżniaj wielkość liter "+i);filter.addView(caseSensitive);
   where=new LinearLayout(a);where.setOrientation(1);p.addView(where);column=edit(where,"Kolumna filtra "+i);
   cols=new LinearLayout(a);cols.setOrientation(1);p.addView(cols);columns=edit(cols,"Kolumny rozdzielone znakiem | "+i);
   limitBox=new LinearLayout(a);limitBox.setOrientation(1);p.addView(limitBox);limit=edit(limitBox,"Maksymalna liczba pozycji "+i);limit.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
   joinBox=new LinearLayout(a);joinBox.setOrientation(1);p.addView(joinBox);join=spinner(joinBox,"Łączenie tekstu "+i,new String[]{"Nowa linia","Spacja"});
   mergeBox=new LinearLayout(a);mergeBox.setOrientation(1);p.addView(mergeBox);label(mergeBox,"Połączenie jeden do jednego; oba pliki muszą mieć dokładnie te same niepuste unikalne klucze.");
   String[] earlier=refs(),choices=new String[earlier.length+1];choices[0]="Wybierz jawnie";System.arraycopy(earlier,0,choices,1,earlier.length);
   left=spinner(mergeBox,"Lewy dokument lub krok "+i,choices);right=spinner(mergeBox,"Prawy dokument lub krok "+i,choices);
   leftKey=edit(mergeBox,"Nagłówek klucza lewy "+i);rightKey=edit(mergeBox,"Nagłówek klucza prawy "+i);
   leftCols=edit(mergeBox,"Kolumny lewe rozdzielone znakiem | "+i);rightCols=edit(mergeBox,"Kolumny prawe rozdzielone znakiem | "+i);
   onSelect(op,()->{int n=op.getSelectedItemPosition();visible(unary,n!=7);visible(filter,n==1||n==2);visible(where,n==2);visible(cols,n==3);visible(limitBox,n==4);visible(joinBox,n==6);visible(mergeBox,n==7);});
  }
  JSONObject value()throws Exception{String k=ops[op.getSelectedItemPosition()];JSONObject j=new JSONObject().put("op",k);
   if("merge_equal".equals(k)){
    DocumentFlow.need(left.getSelectedItemPosition()>0&&right.getSelectedItemPosition()>0&&!ref(left).equals(ref(right)));
    JSONArray lc=new JSONArray(),rc=new JSONArray();for(String x:leftCols.getText().toString().split("\\|",-1))lc.put(x);for(String x:rightCols.getText().toString().split("\\|",-1))rc.put(x);
    return j.put("left",ref(left)).put("right",ref(right)).put("left_key",leftKey.getText().toString()).put("right_key",rightKey.getText().toString()).put("left_columns",lc).put("right_columns",rc);
   }
   j.put("input",ref(input));
   if("where".equals(k))j.put("column",column.getText().toString());
   if("where".equals(k)||"filter_lines".equals(k))j.put("literal",literal.getText().toString()).put("match",match.getSelectedItemPosition()==0?"contains":"equals").put("case_sensitive",caseSensitive.isChecked());
   if("columns".equals(k)){JSONArray c=new JSONArray();for(String x:columns.getText().toString().split("\\|",-1))c.put(x.trim());j.put("columns",c);}
   if("take".equals(k))j.put("limit",Integer.parseInt(limit.getText().toString()));
   if("join".equals(k))j.put("separator",join.getSelectedItemPosition()==0?"newline":"space");
   return j;}
 }
 final class Out{
  LinearLayout p;Spinner input,export;EditText name;
  Out(int i){p=panel("Wynik "+i);input=spinner(p,"Źródło wyniku "+i,refs());name=edit(p,"Nazwa wyniku "+i);export=spinner(p,"Eksport wyniku "+i,new String[]{"Tylko podgląd","TXT","CSV"});}
  JSONObject value()throws Exception{return new JSONObject().put("ref",ref(input)).put("label",name.getText().toString()).put("export",new String[]{"none","txt","csv"}[export.getSelectedItemPosition()]);}
 }
 void addInput(){if(inputs.size()<2&&operations.isEmpty()&&outputs.isEmpty())inputs.add(new Input(inputs.size()+1));}
 void addOp(){if(inputs.size()+operations.size()<12&&outputs.isEmpty())operations.add(new Op(operations.size()+1));}
 void addOut(){if(outputs.size()<6)outputs.add(new Out(outputs.size()+1));}
 void remove(){if(!outputs.isEmpty())rows.removeView(outputs.remove(outputs.size()-1).p);else if(!operations.isEmpty())rows.removeView(operations.remove(operations.size()-1).p);else if(inputs.size()>1)rows.removeView(inputs.remove(inputs.size()-1).p);}
 JSONObject graph()throws Exception{JSONArray in=new JSONArray(),op=new JSONArray(),out=new JSONArray();for(Input x:inputs)in.put(x.value());for(Op x:operations)op.put(x.value());for(Out x:outputs)out.put(x.value());return DocumentManual071.manual(new JSONObject().put("profile","documents").put("title",title.getText().toString()).put("inputs",in).put("operations",op).put("outputs",out));}
}
