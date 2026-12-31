package pl.bob.ledger;
import pl.bob.form.FormRules;
import pl.bob.calc.CalcRules;
import android.app.Activity;
import android.os.Bundle;
import android.content.*;
import android.net.Uri;
import android.text.InputFilter;
import android.text.InputType;
import android.widget.*;
import java.util.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** User-defined fixed typed form, private local records, explicit SAF CSV export. */
public final class LedgerActivity extends Activity {
 private final List<String> labels=new ArrayList<>(),types=new ArrayList<>();
 private final List<EditText> inputs=new ArrayList<>();
 private final List<List<String>> rows=new ArrayList<>();
 private TextView status,listing;private Button add,export;private boolean valid=false;
 private String schema,resultLabel;private byte[] pendingExport;
 private final List<Integer> bindings=new ArrayList<>();private final List<String[]> ops=new ArrayList<>();
 protected void onCreate(Bundle b){
  super.onCreate(b);ScrollView scroll=new ScrollView(this);LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setPadding(20,20,20,20);scroll.addView(root);setContentView(scroll);
  status=new TextView(this);status.setText("Dane zapisuję lokalnie. Eksport CSV tylko po Twoim wyborze.");root.addView(status);
  try{
   byte[] raw;try(InputStream in=getAssets().open("spec.json");ByteArrayOutputStream out=new ByteArrayOutputStream()){
    byte[] buf=new byte[1024];int k;while((k=in.read(buf))!=-1){if(out.size()+k>4096)throw new IOException();out.write(buf,0,k);}raw=out.toByteArray();
   }
   schema=new String(raw,StandardCharsets.UTF_8);JSONObject combined=new JSONObject(schema);JSONArray spec=combined.getJSONArray("fields");if(spec.length()<1||spec.length()>7)throw new IOException();
   for(int i=0;i<spec.length();i++){JSONObject f=spec.getJSONObject(i);String label=f.getString("label"),type=f.getString("type");if(f.length()!=2||label.length()<1||label.length()>36||!Arrays.asList("tekst","liczba","data").contains(type)||labels.contains(label))throw new IOException();labels.add(label);types.add(type);}
   resultLabel=combined.getString("result");if(resultLabel.isEmpty()||resultLabel.length()>36||labels.contains(resultLabel))throw new IOException();
   JSONArray bound=combined.getJSONArray("bindings"),rpn=combined.getJSONObject("calc").getJSONArray("ops");if(bound.length()<1||bound.length()>6)throw new IOException();
   Set<Integer> seen=new HashSet<>();for(int i=0;i<bound.length();i++){int index=bound.getInt(i);if(index<0||index>=types.size()||!types.get(index).equals("liczba")||!seen.add(index))throw new IOException();bindings.add(index);}
   for(int i=0;i<rpn.length();i++){JSONArray op=rpn.getJSONArray(i);if(op.length()!=2)throw new IOException();ops.add(new String[]{op.getString(0),op.getString(1)});}CalcRules.validate(bindings.size(),ops);
   TextView formula=new TextView(this);formula.setText(resultLabel+" = "+combined.getJSONObject("calc").getString("formula")+" (wynik automatyczny)");root.addView(formula);
   restore();valid=true;
  }catch(Exception e){status.setText("Nie udało się potwierdzić formularza lub zapisanych danych. Nie nadpisuję ich.");}
  if(!valid)return;
  for(int i=0;i<types.size();i++){
   TextView label=new TextView(this);label.setText(labels.get(i));root.addView(label);
   EditText box=new EditText(this);box.setHint(labels.get(i));box.setContentDescription(labels.get(i));box.setSingleLine(true);box.setFilters(new InputFilter[]{new InputFilter.LengthFilter(200)});
   if(types.get(i).equals("liczba"))box.setInputType(InputType.TYPE_CLASS_NUMBER|InputType.TYPE_NUMBER_FLAG_DECIMAL|InputType.TYPE_NUMBER_FLAG_SIGNED);
   else if(types.get(i).equals("data"))box.setHint("RRRR-MM-DD");
   inputs.add(box);root.addView(box);
  }
  add=new Button(this);add.setText("Dodaj wpis");root.addView(add);export=new Button(this);export.setText("Eksportuj CSV");root.addView(export);
  listing=new TextView(this);listing.setTextIsSelectable(true);root.addView(listing);refresh();
  add.setOnClickListener(v->insert());export.setOnClickListener(v->choose());
 }
 private void restore()throws Exception{
  String saved=getSharedPreferences("form_private",MODE_PRIVATE).getString("records",null);if(saved==null)return;
  if(saved.length()>2000000)throw new IOException();JSONObject data=new JSONObject(saved);if(!schema.equals(data.getString("schema")))throw new IOException();JSONArray all=data.getJSONArray("rows");if(all.length()>FormRules.LIMIT)throw new IOException();
  for(int i=0;i<all.length();i++){JSONArray a=all.getJSONArray(i);if(a.length()!=types.size()+1)throw new IOException();List<String> row=new ArrayList<>();for(int j=0;j<a.length();j++)row.add(a.getString(j));rows.add(CalculatedFormRules.restore(row,types,bindings,ops));}
 }
 private boolean save(List<List<String>> next)throws Exception{
  JSONArray arr=new JSONArray();for(List<String> row:next){JSONArray v=new JSONArray();for(String x:row)v.put(x);arr.put(v);}
  String data=new JSONObject().put("schema",schema).put("rows",arr).toString();if(data.length()>2000000)return false;
  return getSharedPreferences("form_private",MODE_PRIVATE).edit().putString("records",data).commit();
 }
 private void refresh(){
  StringBuilder s=new StringBuilder("Liczba zapisanych wpisów: "+rows.size()+"\n");
  for(int i=Math.max(0,rows.size()-20);i<rows.size();i++){s.append(i+1).append(". ");for(int j=0;j<labels.size();j++){if(j>0)s.append(" | ");s.append(labels.get(j)).append(": ").append(rows.get(i).get(j));}s.append(" | ").append(resultLabel).append(": ").append(rows.get(i).get(types.size()));s.append('\n');}
  if(rows.size()>20)s.append("Widać ostatnie 20 wpisów; CSV zawiera wszystkie.");
  listing.setText(s.toString());
 }
 private void insert(){
  if(!valid)return;try{
   if(rows.size()>=FormRules.LIMIT)throw new IllegalArgumentException("Limit 1000 wpisów; wyeksportuj CSV.");
   List<String> values=new ArrayList<>();for(EditText input:inputs)values.add(input.getText().toString());List<String> row=CalculatedFormRules.row(values,types,bindings,ops);
   List<List<String>> next=new ArrayList<>(rows);next.add(row);
   if(!save(next))throw new IOException();rows.add(row);for(EditText e:inputs)e.setText("");refresh();status.setText("Wpis zapisany lokalnie.");
  }catch(IllegalArgumentException e){status.setText(e.getMessage());}catch(Exception e){status.setText("Nie potwierdziłem zapisu; zachowałem poprzednie wpisy w pamięci.");}
 }
 private void choose(){
  if(rows.isEmpty()){status.setText("Najpierw dodaj wpis.");return;}
  try{pendingExport=CalculatedFormRules.csv(labels,types,resultLabel,bindings,ops,rows).getBytes(StandardCharsets.UTF_8);if(pendingExport.length>4000000)throw new IOException();Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.setType("text/csv");i.addCategory(Intent.CATEGORY_OPENABLE);i.putExtra(Intent.EXTRA_TITLE,"obliczone-wpisy.csv");startActivityForResult(i,1);}
  catch(Exception e){pendingExport=null;status.setText("Nie potwierdziłem przygotowania CSV.");}
 }
 protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);byte[] csv=pendingExport;pendingExport=null;
  if(request!=1||result!=RESULT_OK||data==null||data.getData()==null||csv==null)return;
  Uri uri=data.getData();if(!"content".equals(uri.getScheme()))return;
  try(OutputStream out=getContentResolver().openOutputStream(uri,"wt")){if(out==null)throw new IOException();out.write(csv);out.flush();status.setText("CSV zapisany w wybranym miejscu.");}
  catch(Exception e){status.setText("Nie potwierdziłem eksportu CSV. Dane lokalne pozostają.");}
 }
}
