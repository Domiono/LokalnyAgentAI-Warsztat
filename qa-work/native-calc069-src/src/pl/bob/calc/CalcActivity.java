package pl.bob.calc;
import android.app.Activity;
import android.os.Bundle;
import android.text.InputFilter;
import android.text.InputType;
import android.widget.*;
import java.util.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Native calculator generated from bounded typed arithmetic spec, entirely offline. */
public final class CalcActivity extends Activity{
 private final List<EditText> inputs=new ArrayList<>();
 private final List<String[]> ops=new ArrayList<>();
 private TextView result;
 protected void onCreate(Bundle b){
  super.onCreate(b);ScrollView scroll=new ScrollView(this);LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setPadding(20,20,20,20);scroll.addView(root);setContentView(scroll);
  TextView info=new TextView(this);info.setText("Kalkulator lokalny. Wynik do 6 miejsc po przecinku. Nie zapisuję wpisywanych danych.");root.addView(info);
  try{
   byte[] raw;try(InputStream in=getAssets().open("spec.json");ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] buf=new byte[1024];int k;while((k=in.read(buf))!=-1){if(out.size()+k>4096)throw new IOException();out.write(buf,0,k);}raw=out.toByteArray();}
   JSONObject spec=new JSONObject(new String(raw,StandardCharsets.UTF_8));if(spec.length()!=3)throw new IOException();String formula=spec.getString("formula");if(formula.length()<3||formula.length()>220||!formula.matches("[a-z0-9_ ,.+*/()-]+"))throw new IOException();
   JSONArray names=spec.getJSONArray("names"),code=spec.getJSONArray("ops");if(names.length()<1||names.length()>6||code.length()<3||code.length()>31)throw new IOException();
   List<String> labels=new ArrayList<>();for(int i=0;i<names.length();i++){String v=names.getString(i);if(!v.matches("[a-z][a-z0-9_]{0,23}")||labels.contains(v))throw new IOException();labels.add(v);}
   for(int i=0;i<code.length();i++){JSONArray a=code.getJSONArray(i);if(a.length()!=2||!(a.get(0) instanceof String)||!(a.get(1) instanceof String))throw new IOException();ops.add(new String[]{a.getString(0),a.getString(1)});}CalcRules.validate(labels.size(),ops);
   TextView formulaView=new TextView(this);formulaView.setText("Wzór: "+formula);root.addView(formulaView);
   for(String label:labels){TextView t=new TextView(this);t.setText(label);root.addView(t);EditText box=new EditText(this);box.setHint(label);box.setContentDescription(label);box.setSingleLine(true);box.setFilters(new InputFilter[]{new InputFilter.LengthFilter(32)});box.setInputType(InputType.TYPE_CLASS_NUMBER|InputType.TYPE_NUMBER_FLAG_DECIMAL|InputType.TYPE_NUMBER_FLAG_SIGNED);inputs.add(box);root.addView(box);}
   Button calc=new Button(this);calc.setText("Oblicz");root.addView(calc);result=new TextView(this);result.setTextSize(24);result.setTextIsSelectable(true);root.addView(result);calc.setOnClickListener(v->runCalc());
  }catch(Exception e){info.setText("Nie potwierdziłem wzoru kalkulatora.");}
 }
 private void runCalc(){try{List<String> values=new ArrayList<>();for(EditText box:inputs)values.add(box.getText().toString());result.setText("Wynik: "+CalcRules.calculate(values,ops));}catch(IllegalArgumentException e){result.setText(e.getMessage());}catch(Exception e){result.setText("Nie można potwierdzić wyniku.");}}
}
