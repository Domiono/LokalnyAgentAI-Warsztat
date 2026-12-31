package pl.localagent.ai;
import android.app.*;import android.widget.*;import android.view.*;import java.util.*;import org.json.*;
final class ProgramManualDialog070{
 interface Done{void accept(JSONObject graph);}
 final Activity a;final LinearLayout box;final List<EditText[]> fields=new ArrayList<>(),labels=new ArrayList<>();final List<CheckBox[]> checks=new ArrayList<>();final List<Spinner[]> choices=new ArrayList<>();final List<CheckBox> outputs=new ArrayList<>();final EditText title;final Button addField;
 ProgramManualDialog070(Activity a,Done done){
  this.a=a;ScrollView scroll=new ScrollView(a);box=new LinearLayout(a);box.setOrientation(1);scroll.addView(box);title=edit("Nazwa programu");addField=button("Dodaj pole",()->field());button("Dodaj działanie",()->operation());field();field();
  AlertDialog d=new AlertDialog.Builder(a).setTitle("Pola i działania programu (bez kodu)").setView(scroll).setNegativeButton("Anuluj",null).setPositiveButton("Pokaż plan",null).create();
  d.setOnShowListener(v->d.getButton(-1).setOnClickListener(w->{try{JSONObject g=graph();d.dismiss();done.accept(g);}catch(Exception e){Toast.makeText(a,"Sprawdź nazwy, zakresy, działania i wszystkie użyte pola.",Toast.LENGTH_LONG).show();}}));d.show();
 }
 EditText edit(String text){EditText e=new EditText(a);e.setHint(text);e.setContentDescription(text);e.setSingleLine(true);box.addView(e);return e;}
 Button button(String text,Runnable run){Button b=new Button(a);b.setText(text);b.setOnClickListener(v->run.run());box.addView(b);return b;}
 CheckBox check(String text){CheckBox c=new CheckBox(a);c.setText(text);box.addView(c);return c;}
 Spinner spinner(String text,List<String> items){TextView l=new TextView(a);l.setText(text);box.addView(l);Spinner s=new Spinner(a);s.setContentDescription(text);ArrayAdapter<String> ad=new ArrayAdapter<>(a,android.R.layout.simple_spinner_dropdown_item,items);s.setAdapter(ad);box.addView(s);return s;}
 void field(){if(fields.size()>=6||!choices.isEmpty())return;int i=fields.size()+1;EditText n=edit("Nazwa pola "+i),lo=edit("Minimum pola "+i),hi=edit("Maksimum pola "+i);lo.setText("0");hi.setText("1000");fields.add(new EditText[]{n,lo,hi});checks.add(new CheckBox[]{check("Całkowite pole "+i),check("Pokaż pole "+i+" w wynikach")});}
 void operation(){if(choices.size()>=12)return;int i=choices.size()+1;List<String> refs=new ArrayList<>();for(int j=0;j<fields.size();j++)refs.add("p"+(j+1)+" · "+fields.get(j)[0].getText().toString());for(int j=0;j<choices.size();j++)if(Arrays.asList("+","-","*","/").contains(choices.get(j)[1].getSelectedItem()))refs.add("r"+(j+1)+" · "+labels.get(j)[0].getText().toString());EditText n=edit("Nazwa działania "+i);Spinner left=spinner("Pierwsze pole działania "+i,refs),op=spinner("Operator działania "+i,Arrays.asList("+","-","*","/","gte","lte","gt","lt","eq")),right=spinner("Drugie pole działania "+i,refs);if(refs.size()>1)right.setSelection(1);labels.add(new EditText[]{n,edit("Tekst jeśli prawda "+i),edit("Tekst jeśli fałsz "+i)});choices.add(new Spinner[]{left,op,right});CheckBox c=check("Pokaż działanie "+i+" w wynikach");c.setChecked(true);outputs.add(c);}
 JSONObject graph()throws Exception{
  JSONArray in=new JSONArray(),op=new JSONArray(),out=new JSONArray();for(int j=0;j<fields.size();j++){EditText[] x=fields.get(j);CheckBox[] c=checks.get(j);in.put(new JSONObject().put("label",x[0].getText().toString()).put("min",x[1].getText().toString()).put("max",x[2].getText().toString()).put("integer",c[0].isChecked()));if(c[1].isChecked())out.put("p"+(j+1));}
  for(int j=0;j<choices.size();j++){EditText[] x=labels.get(j);Spinner[] s=choices.get(j);op.put(new JSONObject().put("label",x[0].getText().toString()).put("left",s[0].getSelectedItem().toString().split(" · ",2)[0]).put("operator",s[1].getSelectedItem()).put("right",s[2].getSelectedItem().toString().split(" · ",2)[0]).put("yes",x[1].getText().toString()).put("no",x[2].getText().toString()));if(outputs.get(j).isChecked())out.put("r"+(j+1));}
  return ProgramAdvice070.manual(new JSONObject().put("title",title.getText().toString()).put("inputs",in).put("operations",op).put("outputs",out));
 }
}
