package pl.localagent.ai;
import android.app.*;import android.widget.*;import android.view.*;import java.util.*;import org.json.*;
final class CollectionManualDialog071{
 interface Done{void accept(JSONObject graph);}
 final Activity a;final LinearLayout box,rows;final EditText title;final List<Field> fields=new ArrayList<>(),params=new ArrayList<>();final List<Computed> computed=new ArrayList<>();final List<Op> operations=new ArrayList<>();final List<Out> outputs=new ArrayList<>();
 final String[] types={"tekst","liczba","data"},ops={"where","sort","columns","take","count","sum"};
 CollectionManualDialog071(Activity a,Done done){
  this.a=a;ScrollView scroll=new ScrollView(a);box=new LinearLayout(a);box.setOrientation(1);scroll.addView(box);title=edit(box,"Nazwa programu rejestru");label(box,"Pola wpisu, parametry filtrów, kolejne kroki i wyniki. Dane zostają w gotowej aplikacji; bez edycji lub usuwania istniejących wpisów.");
  rows=new LinearLayout(a);rows.setOrientation(1);box.addView(rows);button(box,"Dodaj pole wpisu",()->addField(false));button(box,"Dodaj pole wyliczane",()->addComputed());button(box,"Dodaj parametr filtra",()->addField(true));button(box,"Dodaj krok rejestru",()->addOp());button(box,"Dodaj wynik rejestru",()->addOut());button(box,"Usuń ostatni element",()->remove());addField(false);
  AlertDialog d=new AlertDialog.Builder(a).setTitle("Pola i kroki rejestru (bez kodu)").setView(scroll).setNegativeButton("Anuluj",null).setPositiveButton("Pokaż plan",null).create();
  d.setOnShowListener(v->d.getButton(-1).setOnClickListener(w->{try{JSONObject g=graph();d.dismiss();done.accept(g);}catch(Exception e){Toast.makeText(a,"Sprawdź połączenia, typy, nazwy, filtry i wyniki. Każdy krok i parametr musi prowadzić do wyniku.",Toast.LENGTH_LONG).show();}}));d.show();
 }
 void label(LinearLayout p,String text){TextView t=new TextView(a);t.setText(text);p.addView(t);}
 EditText edit(LinearLayout p,String hint){EditText e=new EditText(a);e.setHint(hint);e.setContentDescription(hint);e.setSingleLine(true);p.addView(e);return e;}
 Button button(LinearLayout p,String text,Runnable run){Button b=new Button(a);b.setText(text);b.setOnClickListener(v->run.run());p.addView(b);return b;}
 Spinner spinner(LinearLayout p,String name,String[] opts){label(p,name);Spinner s=new Spinner(a);s.setContentDescription(name);s.setAdapter(new ArrayAdapter<String>(a,android.R.layout.simple_spinner_dropdown_item,opts));p.addView(s);return s;}
 LinearLayout panel(String heading){LinearLayout l=new LinearLayout(a);l.setOrientation(1);label(l,heading);rows.addView(l);return l;}
 LinearLayout sub(LinearLayout p){LinearLayout l=new LinearLayout(a);l.setOrientation(1);p.addView(l);return l;}
 void visible(View v,boolean yes){v.setVisibility(yes?View.VISIBLE:View.GONE);}
 void onSelect(Spinner s,Runnable run){s.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){public void onItemSelected(AdapterView<?> p,View v,int j,long id){run.run();}public void onNothingSelected(AdapterView<?> p){}});run.run();}
 final class Field{LinearLayout p;EditText name;Spinner type;Field(int i,boolean param){String kind=param?"parametru filtra ":"pola wpisu ";p=panel((param?"Parametr ":"Pole ")+i);name=edit(p,"Nazwa "+kind+i);type=spinner(p,"Typ "+kind+i,new String[]{"Tekst","Liczba","Data"});}JSONObject value()throws Exception{return new JSONObject().put("label",name.getText().toString()).put("type",types[type.getSelectedItemPosition()]);}}
 String[] refs(){ArrayList<String> r=new ArrayList<>();r.add("records · Zapisane wpisy");for(int i=1;i<=operations.size();i++)r.add("r"+i+" · Krok "+i);return r.toArray(new String[0]);}
 String[] fields(boolean param){List<Field> a=param?params:fields;ArrayList<String> r=new ArrayList<>();for(int i=1;i<=a.size();i++)r.add((param?"p":"f")+i+" · "+a.get(i-1).name.getText().toString());if(!param)for(int j=0;j<computed.size();j++)r.add("c"+(j+1)+" · "+computed.get(j).name.getText().toString());return r.toArray(new String[0]);}
 String displayField(String id){for(String f:fields(false)){String[] x=f.split(" · ",2);if(x[0].equals(id))return x.length==2&&!x[1].isEmpty()?x[1]:"Pole";}return "Brak pola";}
 final class Computed{
  final LinearLayout p;final EditText name,literal;final Spinner choice;final TextView preview;final List<String[]> options=new ArrayList<>(),tokens=new ArrayList<>();
  Computed(int i){p=panel("Pole wyliczane "+i);name=edit(p,"Nazwa pola wyliczanego "+i);ArrayList<String> names=new ArrayList<>();
   for(int j=0;j<fields.size();j++)if(fields.get(j).type.getSelectedItemPosition()==1){String id="f"+(j+1);options.add(new String[]{"field",id});names.add(displayField(id));}
   for(int j=0;j<computed.size();j++){String id="c"+(j+1);options.add(new String[]{"field",id});names.add(displayField(id));}
   options.add(new String[]{"literal",""});names.add("Liczba stała");for(String op:new String[]{"+","-","*","/","(",")"}){options.add(new String[]{("(".equals(op)||")".equals(op))?"brace":"operator",op});names.add(op);}
   choice=spinner(p,"Element wzoru "+i,names.toArray(new String[0]));literal=edit(p,"Liczba stała wzoru "+i);literal.setInputType(android.text.InputType.TYPE_CLASS_NUMBER|android.text.InputType.TYPE_NUMBER_FLAG_DECIMAL);preview=new TextView(a);preview.setContentDescription("Podgląd wzoru "+i);p.addView(preview);onSelect(choice,()->visible(literal,"literal".equals(options.get(choice.getSelectedItemPosition())[0])));
   button(p,"Dodaj element wzoru "+i,()->{if(tokens.size()>=31)return;String[] op=options.get(choice.getSelectedItemPosition());tokens.add(new String[]{op[0],"literal".equals(op[0])?literal.getText().toString():op[1]});draw();});button(p,"Usuń ostatni element wzoru "+i,()->{if(!tokens.isEmpty())tokens.remove(tokens.size()-1);draw();});
  }
  void draw(){ArrayList<String> words=new ArrayList<>();for(String[] t:tokens)words.add("field".equals(t[0])?displayField(t[1]):t[1]);preview.setText(String.join(" ",words));}
  JSONObject value()throws Exception{JSONArray ts=new JSONArray();for(String[] t:tokens)ts.put(new JSONObject().put("kind",t[0]).put("value",t[1]));return new JSONObject().put("label",name.getText().toString()).put("tokens",ts);}
 }
 void addComputed(){if(!operations.isEmpty()||!outputs.isEmpty()||computed.size()>=4||fields.size()+computed.size()>=8)return;boolean numeric=!computed.isEmpty();for(Field f:fields)numeric|=f.type.getSelectedItemPosition()==1;if(!numeric){Toast.makeText(a,"Najpierw dodaj pole liczbowe wpisu.",Toast.LENGTH_SHORT).show();return;}computed.add(new Computed(computed.size()+1));}
 String ref(Spinner s){return s.getSelectedItem().toString().split(" · ",2)[0];}
 final class Op{
  LinearLayout p,fieldBox,where,dirBox,colBox,limitBox;Spinner input,op,field,param,rel,dir;EditText limit;List<CheckBox> columns=new ArrayList<>();List<String> columnIds=new ArrayList<>();
  Op(int i){p=panel("Krok rejestru "+i);input=spinner(p,"Źródło kroku rejestru "+i,refs());op=spinner(p,"Działanie rejestru "+i,new String[]{"Filtruj","Sortuj","Wybierz kolumny","Pierwsze pozycje","Policz pozycje","Suma"});
   fieldBox=sub(p);field=spinner(fieldBox,"Pole działania rejestru "+i,fields(false));
   where=sub(p);param=spinner(where,"Parametr działania rejestru "+i,fields(true));rel=spinner(where,"Porównanie rejestru "+i,new String[]{"Równa się","Zawiera",">","≥","<","≤"});
   dirBox=sub(p);dir=spinner(dirBox,"Kierunek sortowania "+i,new String[]{"Rosnąco","Malejąco"});colBox=sub(p);
   for(String f:fields(false)){CheckBox c=new CheckBox(a);c.setText("Pokaż kolumnę "+f+" w kroku "+i);colBox.addView(c);columns.add(c);columnIds.add(f.split(" · ",2)[0]);}
   limitBox=sub(p);limit=edit(limitBox,"Maksymalna liczba wpisów "+i);limit.setText("10");limit.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
   onSelect(op,()->{int n=op.getSelectedItemPosition();visible(fieldBox,n==0||n==1||n==5);visible(where,n==0);visible(dirBox,n==1);visible(colBox,n==2);visible(limitBox,n==3);});
  }
  JSONObject value()throws Exception{String k=ops[op.getSelectedItemPosition()];JSONObject j=new JSONObject().put("op",k).put("input",ref(input));
   if(Arrays.asList("where","sort","sum").contains(k))j.put("field",ref(field));if("where".equals(k))j.put("parameter",ref(param)).put("relation",new String[]{"eq","contains","gt","gte","lt","lte"}[rel.getSelectedItemPosition()]);
   if("sort".equals(k))j.put("direction",dir.getSelectedItemPosition()==0?"asc":"desc");
   if("columns".equals(k)){JSONArray a=new JSONArray();for(int i=0;i<columns.size();i++)if(columns.get(i).isChecked())a.put(columnIds.get(i));j.put("fields",a);}
   if("take".equals(k))j.put("limit",Integer.parseInt(limit.getText().toString()));return j;}
 }
 final class Out{LinearLayout p;Spinner input,export;EditText name;Out(int i){p=panel("Wynik rejestru "+i);input=spinner(p,"Źródło wyniku rejestru "+i,refs());name=edit(p,"Nazwa wyniku rejestru "+i);export=spinner(p,"Zapis wyniku rejestru "+i,new String[]{"Tylko podgląd","TXT","CSV"});}JSONObject value()throws Exception{return new JSONObject().put("ref",ref(input)).put("label",name.getText().toString()).put("export",new String[]{"none","txt","csv"}[export.getSelectedItemPosition()]);}}
 void addField(boolean param){List<Field> x=param?params:fields;if(operations.isEmpty()&&outputs.isEmpty()&&(param||computed.isEmpty())&&x.size()<(param?6:8))x.add(new Field(x.size()+1,param));}
 void addOp(){if(operations.size()<12&&outputs.isEmpty())operations.add(new Op(operations.size()+1));}
 void addOut(){if(outputs.size()<6)outputs.add(new Out(outputs.size()+1));}
 void remove(){if(!outputs.isEmpty())rows.removeView(outputs.remove(outputs.size()-1).p);else if(!operations.isEmpty())rows.removeView(operations.remove(operations.size()-1).p);else if(!params.isEmpty())rows.removeView(params.remove(params.size()-1).p);else if(!computed.isEmpty())rows.removeView(computed.remove(computed.size()-1).p);else if(fields.size()>1)rows.removeView(fields.remove(fields.size()-1).p);}
 JSONObject graph()throws Exception{JSONArray f=new JSONArray(),p=new JSONArray(),o=new JSONArray(),out=new JSONArray();for(Field x:fields)f.put(x.value());for(Field x:params)p.put(x.value());for(Op x:operations)o.put(x.value());for(Out x:outputs)out.put(x.value());JSONObject form=new JSONObject().put("profile","collection").put("title",title.getText().toString()).put("fields",f).put("parameters",p).put("operations",o).put("outputs",out);if(!computed.isEmpty()){JSONArray c=new JSONArray();for(Computed x:computed)c.put(x.value());form.put("computed",c);}return CollectionManual071.manual(form);}
}
