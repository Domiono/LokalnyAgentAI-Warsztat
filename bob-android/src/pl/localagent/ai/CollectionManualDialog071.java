package pl.localagent.ai;
import android.app.*;import android.widget.*;import android.view.*;import java.util.*;import org.json.*;
final class CollectionManualDialog071{
 interface Done{void accept(JSONObject graph);}
 final Activity a;final LinearLayout box,rows,header;final ScrollView scroll;final EditText title;final TextView pageStatus;final Button previous,next,add,remove,review;final AlertDialog dialog;
 final CollectionWizard076 wizard=new CollectionWizard076();final Map<CollectionWizard076.Page,View> pages=new LinkedHashMap<>();
 final List<Field> fields=new ArrayList<>(),params=new ArrayList<>();final List<Computed> computed=new ArrayList<>();final List<Op> operations=new ArrayList<>();final List<Out> outputs=new ArrayList<>();
 final String[] types={"tekst","liczba","data"},ops={"where","sort","columns","take","count","sum"};
 CollectionManualDialog071(Activity a,Done done){
  this.a=a;box=new LinearLayout(a);box.setOrientation(1);box.setFocusableInTouchMode(true);header=new LinearLayout(a);header.setOrientation(1);box.addView(header);
  pageStatus=new TextView(a);pageStatus.setTextSize(17);header.addView(pageStatus);
  scroll=new ScrollView(a);scroll.setFillViewport(true);box.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
  rows=new LinearLayout(a);rows.setOrientation(1);scroll.addView(rows);
  LinearLayout intro=new LinearLayout(a);intro.setOrientation(1);rows.addView(intro);pages.put(wizard.current(),intro);
  title=edit(intro,"Nazwa programu rejestru");label(intro,"Ustaw kolejne pola, wzory, filtry i wyniki. Wstecz zachowuje dotychczasowe ustawienia w tym oknie. Zamknięcie lub restart odrzuca ten niezapisany szkic. Dane zostają w gotowej aplikacji.");
  LinearLayout nav=new LinearLayout(a);box.addView(nav);previous=navButton(nav,"Wstecz",()->navigate(false));next=navButton(nav,"Dalej",()->navigate(true));add=navButton(nav,"Dodaj",()->chooseAdd());remove=navButton(nav,"Usuń",()->confirmRemove());
  LinearLayout actions=new LinearLayout(a);box.addView(actions);navButton(actions,"Anuluj",()->confirmCancel());review=navButton(actions,"Pokaż plan",()->finish(done));
  dialog=new AlertDialog.Builder(a).setTitle("Kreator rejestru (bez kodu)").setView(box).create();dialog.setCanceledOnTouchOutside(false);
  dialog.setOnCancelListener(v->wizard.cancel());dialog.setOnDismissListener(v->wizard.cancel());
  dialog.setOnKeyListener((v,key,event)->{if(key!=KeyEvent.KEYCODE_BACK||event.getAction()!=KeyEvent.ACTION_UP)return false;if(wizard.canPrevious()){navigate(false);return true;}confirmCancel();return true;});
  addField(false);wizard.first();render();dialog.show();if(dialog.getWindow()!=null){dialog.getWindow().setLayout(-1,-1);dialog.getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE|WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN);}
 }
 void finish(Done done){if(!wizard.reviewable())return;try{JSONObject g=graph();wizard.finish();dialog.dismiss();done.accept(g);}catch(Exception e){Toast.makeText(a,"Sprawdź połączenia, typy, nazwy, filtry i wyniki. Każdy krok i parametr musi prowadzić do wyniku.",Toast.LENGTH_LONG).show();}}
 Button navButton(LinearLayout p,String text,Runnable run){Button b=new Button(a);b.setText(text);b.setAllCaps(false);b.setOnClickListener(v->run.run());p.addView(b,new LinearLayout.LayoutParams(0,-2,1));return b;}
 void hideKeyboard(){View v=dialog==null?null:dialog.getCurrentFocus();if(v!=null){android.view.inputmethod.InputMethodManager im=(android.view.inputmethod.InputMethodManager)a.getSystemService(android.content.Context.INPUT_METHOD_SERVICE);if(im!=null)im.hideSoftInputFromWindow(v.getWindowToken(),0);v.clearFocus();}}
 void navigate(boolean forward){hideKeyboard();if(forward)wizard.next();else wizard.previous();render();}
 void enableTree(View v,boolean yes){v.setEnabled(yes);if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++)enableTree(g.getChildAt(i),yes);}}
 void render(){CollectionWizard076.Page selected=wizard.current();for(Map.Entry<CollectionWizard076.Page,View> e:pages.entrySet()){visible(e.getValue(),e.getKey()==selected);enableTree(e.getValue(),wizard.editable(e.getKey()));}pageStatus.setText(wizard.position()+"/"+wizard.size()+" · "+selected.heading()+(wizard.editable(selected)?"":" · Powiązane późniejsze elementy: tylko podgląd"));previous.setEnabled(wizard.canPrevious());next.setEnabled(wizard.canNext());add.setEnabled(!wizard.addable().isEmpty());remove.setEnabled(wizard.removable());review.setEnabled(wizard.reviewable());scroll.post(()->scroll.scrollTo(0,0));}
 void chooseAdd(){hideKeyboard();List<CollectionWizard076.Kind> choices=wizard.addable();if(choices.isEmpty())return;String[] labels=new String[choices.size()];for(int i=0;i<labels.length;i++)labels[i]=choices.get(i).label;new AlertDialog.Builder(a).setTitle("Dodaj element rejestru").setItems(labels,(d,i)->{CollectionWizard076.Kind k=choices.get(i);if(!wizard.addable().contains(k))return;switch(k){case FIELD:addField(false);break;case COMPUTED:addComputed();break;case PARAM:addField(true);break;case OP:addOp();break;case OUT:addOut();break;default:return;}render();}).setNegativeButton("Anuluj",null).show();}
 void confirmRemove(){CollectionWizard076.Page selected=wizard.current();if(!wizard.removable())return;hideKeyboard();new AlertDialog.Builder(a).setTitle("Usunąć ten niezapisany element?").setMessage(selected.heading()).setNegativeButton("Nie",null).setPositiveButton("Usuń",(d,w)->{if(wizard.current()!=selected||!wizard.removable())return;remove();render();}).show();}
 void confirmCancel(){hideKeyboard();new AlertDialog.Builder(a).setTitle("Odrzucić niezapisany szkic?").setNegativeButton("Wróć do szkicu",null).setPositiveButton("Odrzuć",(d,w)->{wizard.cancel();dialog.dismiss();}).show();}
 void label(LinearLayout p,String text){TextView t=new TextView(a);t.setText(text);p.addView(t);}
 EditText edit(LinearLayout p,String hint){EditText e=new EditText(a);e.setHint(hint);e.setContentDescription(hint);e.setSingleLine(true);p.addView(e);return e;}
 Button button(LinearLayout p,String text,Runnable run){Button b=new Button(a);b.setText(text);b.setOnClickListener(v->run.run());p.addView(b);return b;}
 Spinner spinner(LinearLayout p,String name,String[] opts){label(p,name);Spinner s=new Spinner(a);s.setContentDescription(name);s.setAdapter(new ArrayAdapter<String>(a,android.R.layout.simple_spinner_dropdown_item,opts));p.addView(s);return s;}
 LinearLayout panel(CollectionWizard076.Kind kind,String heading){LinearLayout l=new LinearLayout(a);l.setOrientation(1);label(l,heading);rows.addView(l);pages.put(wizard.add(kind),l);return l;}
 LinearLayout sub(LinearLayout p){LinearLayout l=new LinearLayout(a);l.setOrientation(1);p.addView(l);return l;}
 void visible(View v,boolean yes){v.setVisibility(yes?View.VISIBLE:View.GONE);}
 void onSelect(Spinner s,Runnable run){s.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){public void onItemSelected(AdapterView<?> p,View v,int j,long id){run.run();}public void onNothingSelected(AdapterView<?> p){}});run.run();}
 final class Field{LinearLayout p;EditText name;Spinner type;Field(int i,boolean param){String kind=param?"parametru filtra ":"pola wpisu ";p=panel(param?CollectionWizard076.Kind.PARAM:CollectionWizard076.Kind.FIELD,(param?"Parametr ":"Pole ")+i);name=edit(p,"Nazwa "+kind+i);type=spinner(p,"Typ "+kind+i,new String[]{"Tekst","Liczba","Data"});}JSONObject value()throws Exception{return new JSONObject().put("label",name.getText().toString()).put("type",types[type.getSelectedItemPosition()]);}}
 String[] refs(){ArrayList<String> r=new ArrayList<>();r.add("records · Zapisane wpisy");for(int i=1;i<=operations.size();i++)r.add("r"+i+" · Krok "+i);return r.toArray(new String[0]);}
 String[] fields(boolean param){List<Field> a=param?params:fields;ArrayList<String> r=new ArrayList<>();for(int i=1;i<=a.size();i++)r.add((param?"p":"f")+i+" · "+a.get(i-1).name.getText().toString());if(!param)for(int j=0;j<computed.size();j++)r.add("c"+(j+1)+" · "+computed.get(j).name.getText().toString());return r.toArray(new String[0]);}
 String displayField(String id){for(String f:fields(false)){String[] x=f.split(" · ",2);if(x[0].equals(id))return x.length==2&&!x[1].isEmpty()?x[1]:"Pole";}return "Brak pola";}
 final class Computed{
  final LinearLayout p;final EditText name,literal;final Spinner choice;final TextView preview;final List<String[]> options=new ArrayList<>(),tokens=new ArrayList<>();
  Computed(int i){p=panel(CollectionWizard076.Kind.COMPUTED,"Pole wyliczane "+i);name=edit(p,"Nazwa pola wyliczanego "+i);ArrayList<String> names=new ArrayList<>();
   for(int j=0;j<fields.size();j++)if(fields.get(j).type.getSelectedItemPosition()==1){String id="f"+(j+1);options.add(new String[]{"field",id});names.add(displayField(id));}
   for(int j=0;j<computed.size();j++){String id="c"+(j+1);options.add(new String[]{"field",id});names.add(displayField(id));}
   options.add(new String[]{"literal",""});names.add("Liczba stała");for(String op:new String[]{"+","-","*","/","(",")"}){options.add(new String[]{("(".equals(op)||")".equals(op))?"brace":"operator",op});names.add(op);}
   choice=spinner(p,"Element wzoru "+i,names.toArray(new String[0]));literal=edit(p,"Liczba stała wzoru "+i);literal.setInputType(android.text.InputType.TYPE_CLASS_NUMBER|android.text.InputType.TYPE_NUMBER_FLAG_DECIMAL);preview=new TextView(a);preview.setContentDescription("Podgląd wzoru "+i);p.addView(preview);onSelect(choice,()->visible(literal,"literal".equals(options.get(choice.getSelectedItemPosition())[0])));
   button(p,"Dodaj element wzoru "+i,()->{if(tokens.size()>=31)return;String[] op=options.get(choice.getSelectedItemPosition());tokens.add(new String[]{op[0],"literal".equals(op[0])?literal.getText().toString():op[1]});draw();});button(p,"Usuń ostatni element wzoru "+i,()->{if(!tokens.isEmpty())tokens.remove(tokens.size()-1);draw();});
  }
  void draw(){ArrayList<String> words=new ArrayList<>();for(String[] t:tokens)words.add("field".equals(t[0])?displayField(t[1]):t[1]);preview.setText(String.join(" ",words));}
  JSONObject value()throws Exception{JSONArray ts=new JSONArray();for(String[] t:tokens)ts.put(new JSONObject().put("kind",t[0]).put("value",t[1]));return new JSONObject().put("label",name.getText().toString()).put("tokens",ts);}
 }
 void addComputed(){if(!wizard.addable().contains(CollectionWizard076.Kind.COMPUTED))return;boolean numeric=!computed.isEmpty();for(Field f:fields)numeric|=f.type.getSelectedItemPosition()==1;if(!numeric){Toast.makeText(a,"Najpierw dodaj pole liczbowe wpisu.",Toast.LENGTH_SHORT).show();return;}computed.add(new Computed(computed.size()+1));}
 String ref(Spinner s){return s.getSelectedItem().toString().split(" · ",2)[0];}
 final class Op{
  LinearLayout p,fieldBox,where,dirBox,colBox,limitBox;Spinner input,op,field,param,rel,dir;EditText limit;List<CheckBox> columns=new ArrayList<>();List<String> columnIds=new ArrayList<>();
  Op(int i){p=panel(CollectionWizard076.Kind.OP,"Krok rejestru "+i);input=spinner(p,"Źródło kroku rejestru "+i,refs());op=spinner(p,"Działanie rejestru "+i,new String[]{"Filtruj","Sortuj","Wybierz kolumny","Pierwsze pozycje","Policz pozycje","Suma"});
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
 final class Out{LinearLayout p;Spinner input,export;EditText name;Out(int i){p=panel(CollectionWizard076.Kind.OUT,"Wynik rejestru "+i);input=spinner(p,"Źródło wyniku rejestru "+i,refs());name=edit(p,"Nazwa wyniku rejestru "+i);export=spinner(p,"Zapis wyniku rejestru "+i,new String[]{"Tylko podgląd","TXT","CSV"});}JSONObject value()throws Exception{return new JSONObject().put("ref",ref(input)).put("label",name.getText().toString()).put("export",new String[]{"none","txt","csv"}[export.getSelectedItemPosition()]);}}
 void addField(boolean param){List<Field> x=param?params:fields;if(wizard.addable().contains(param?CollectionWizard076.Kind.PARAM:CollectionWizard076.Kind.FIELD))x.add(new Field(x.size()+1,param));}
 void addOp(){if(wizard.addable().contains(CollectionWizard076.Kind.OP))operations.add(new Op(operations.size()+1));}
 void addOut(){if(wizard.addable().contains(CollectionWizard076.Kind.OUT))outputs.add(new Out(outputs.size()+1));}
 void remove(){CollectionWizard076.Page p=wizard.current();if(!wizard.removable())return;switch(p.kind){case OUT:outputs.remove(outputs.size()-1);break;case OP:operations.remove(operations.size()-1);break;case PARAM:params.remove(params.size()-1);break;case COMPUTED:computed.remove(computed.size()-1);break;case FIELD:fields.remove(fields.size()-1);break;default:return;}rows.removeView(pages.remove(p));wizard.remove();}
 JSONObject graph()throws Exception{JSONArray f=new JSONArray(),p=new JSONArray(),o=new JSONArray(),out=new JSONArray();for(Field x:fields)f.put(x.value());for(Field x:params)p.put(x.value());for(Op x:operations)o.put(x.value());for(Out x:outputs)out.put(x.value());JSONObject form=new JSONObject().put("profile","collection").put("title",title.getText().toString()).put("fields",f).put("parameters",p).put("operations",o).put("outputs",out);if(!computed.isEmpty()){JSONArray c=new JSONArray();for(Computed x:computed)c.put(x.value());form.put("computed",c);}return CollectionManual071.manual(form);}
}
