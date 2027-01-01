package pl.localagent.ai;
import android.app.*;
import android.content.Context;
import android.view.*;
import android.widget.*;
import java.util.*;
import static pl.localagent.ai.GeometryVisualForm070.*;
/** Optional visual component editor; no JSON, code, named object presets or file writer. */
final class GeometryAssemblyVisual071{
 interface Listener{void ready(GeometryAssemblyTyped071 plan);}
 interface Revision{boolean ready(String name,double[] material,double[] pivot);}
 static EditText text(LinearLayout p,String title,String value){label(p,title);EditText v=new EditText(p.getContext());v.setSingleLine(true);v.setText(value);v.setContentDescription(title);p.addView(v);return v;}
 static String[] strings(double[] a){String[] s=new String[a.length];for(int i=0;i<a.length;i++)s[i]=GeometryTypedPlan070.n(a[i]);return s;}
 static final class ContactRow{
  final LinearLayout root;final Spinner lower,upper;final EditText[][] points;
  ContactRow(Context c,String[] names){root=col(c);label(root,"Styk — trzy różne punkty na wspólnej poziomej powierzchni");
   lower=pick(root,"Dolna część",names);upper=pick(root,"Górna część",names);upper.setSelection(1);
   points=new EditText[][]{coords(root,"Punkt 1",new String[]{"0","0","0"}),coords(root,"Punkt 2",new String[]{"5","0","0"}),coords(root,"Punkt 3",new String[]{"0","5","0"})};
  }
  GeometryAssemblyTyped071.Contact read()throws Exception{return new GeometryAssemblyTyped071.Contact(lower.getSelectedItem().toString(),upper.getSelectedItem().toString(),new double[][]{triple(points[0]),triple(points[1]),triple(points[2])});}
 }
 static void show(Activity c,Listener listener){
  LinearLayout form=col(c);form.setPadding(dp(c,16),dp(c,10),dp(c,16),dp(c,12));ScrollView scroll=new ScrollView(c);scroll.addView(form);
  label(form,"Dodaj od dwóch do sześciu oddzielnych części. Każda może składać się z dowolnych prostych brył, mieć własny materiał, położenie i punkt obrotu. Po dodaniu części wskaż trzy punkty każdego styku.");
  EditText name=text(form,"Nazwa części (a–z, cyfry, _)","czesc1");EditText[] position=coords(form,"Położenie części",new String[]{"0","0","0"}),pivot=coords(form,"Punkt obrotu części",new String[]{"0","0","0"});
  List<GeometryAssemblyTyped071.Component> components=new ArrayList<>();List<ContactRow> contactRows=new ArrayList<>();LinearLayout items=col(c),contacts=col(c);
  Button add=new Button(c),remove=new Button(c),ac=new Button(c),rc=new Button(c);add.setText("Ustaw i dodaj część");remove.setText("Usuń ostatnią część");ac.setText("Dodaj styk");rc.setText("Usuń ostatni styk");
  form.addView(add);form.addView(remove);form.addView(items);form.addView(contacts);form.addView(ac);form.addView(rc);TextView error=new TextView(c);form.addView(error);
  Runnable redraw=()->{items.removeAllViews();for(GeometryAssemblyTyped071.Component q:components)label(items,q.name+" · osobna część");name.setText("czesc"+(components.size()+1));};
  AlertDialog dialog=new AlertDialog.Builder(c).setTitle("Zestaw edytowalnych części (test)").setView(scroll).setNegativeButton("Anuluj",null).setPositiveButton("Sprawdź zestaw części",null).create();
  add.setOnClickListener(v->{try{
   if(components.size()>=6)throw new IllegalArgumentException();String n=name.getText().toString().trim();if(!n.matches("[a-z][a-z0-9_]{0,23}"))throw new IllegalArgumentException();for(GeometryAssemblyTyped071.Component q:components)if(q.name.equals(n))throw new IllegalArgumentException();
   double[] o=triple(position),p=triple(pivot);add.setEnabled(false);GeometryVisualForm070.show(c,plan->{try{if(!dialog.isShowing())return;components.add(new GeometryAssemblyTyped071.Component(n,plan,o,p));redraw.run();error.setText("Dodano osobną część.");}catch(Exception x){error.setText("Nie potwierdziłem części.");}finally{add.setEnabled(true);}},()->add.setEnabled(true));
  }catch(Exception e){add.setEnabled(true);error.setText("Uzupełnij osobną krótką nazwę i położenie części.");}});
  remove.setOnClickListener(v->{if(!components.isEmpty()){components.remove(components.size()-1);contactRows.clear();contacts.removeAllViews();redraw.run();error.setText("Po zmianie części dodaj styki ponownie.");}});
  ac.setOnClickListener(v->{if(components.size()<2||contactRows.size()>=15){error.setText("Najpierw dodaj dwie części.");return;}String[] n=new String[components.size()];for(int i=0;i<n.length;i++)n[i]=components.get(i).name;ContactRow row=new ContactRow(c,n);contactRows.add(row);contacts.addView(row.root);});
  rc.setOnClickListener(v->{if(!contactRows.isEmpty())contacts.removeView(contactRows.remove(contactRows.size()-1).root);});
  dialog.setOnShowListener(v->dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(w->{try{List<GeometryAssemblyTyped071.Contact> rows=new ArrayList<>();for(ContactRow q:contactRows)rows.add(q.read());GeometryAssemblyTyped071 plan=new GeometryAssemblyTyped071(components,rows);dialog.dismiss();listener.ready(plan);}catch(Exception e){error.setText("Sprawdź nazwy, co najmniej dwie części, ich położenie i styki.");}}));dialog.show();
 }
 static void revision(Activity c,List<GeometryAssemblyTyped071.Component> parts,Revision listener,Runnable cancel){
  LinearLayout form=col(c);ScrollView scroll=new ScrollView(c);scroll.addView(form);String[] names=new String[parts.size()];for(int i=0;i<names.length;i++)names[i]=parts.get(i).name;
  Spinner target=pick(form,"Część do zmiany",names);String[] labels={"Nowy czerwony","Nowy zielony","Nowy niebieski","Nowa metaliczność","Nowa szorstkość"};EditText[] m=new EditText[5];for(int i=0;i<5;i++)m[i]=num(form,labels[i]+" (0–100%)","0");EditText[] pivot=coords(form,"Nowy punkt obrotu",new String[]{"0","0","0"});
  Runnable fill=()->{GeometryAssemblyTyped071.Component q=parts.get(target.getSelectedItemPosition());String[] material=strings(q.materialPercent()),p=strings(q.pivotCm());for(int i=0;i<5;i++)m[i].setText(material[i]);for(int i=0;i<3;i++)pivot[i].setText(p[i]);};
  target.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){public void onNothingSelected(AdapterView<?> v){}public void onItemSelected(AdapterView<?> a,View v,int which,long id){fill.run();}});fill.run();TextView error=new TextView(c);form.addView(error);final boolean[] chosen={false};
  AlertDialog dialog=new AlertDialog.Builder(c).setTitle("Zmień jedną część").setView(scroll).setNegativeButton("Anuluj",null).setPositiveButton("Sprawdź zmianę części",null).create();
  dialog.setOnDismissListener(v->{if(!chosen[0])cancel.run();});
  dialog.setOnShowListener(v->dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(w->{try{double[] mat=new double[5];for(int i=0;i<5;i++)mat[i]=d(m[i]);double[] p=triple(pivot);String n=target.getSelectedItem().toString();if(listener.ready(n,mat,p)){chosen[0]=true;dialog.dismiss();}else error.setText("Nie potwierdziłem zmiany. Sprawdź wartości; poprzedni model zachowany.");}catch(Exception e){error.setText("Sprawdź wartości materiału i punkt obrotu.");}}));dialog.show();
 }
}
