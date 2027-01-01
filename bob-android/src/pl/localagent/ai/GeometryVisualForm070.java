package pl.localagent.ai;
import android.app.*;
import android.content.Context;
import android.graphics.*;
import android.text.InputType;
import android.view.*;
import android.widget.*;
import java.util.*;
/** Optional visual host form. No text model, no JSON, no project access or writer. */
final class GeometryVisualForm070 {
 interface Listener{void ready(GeometryTypedPlan070 plan);}
 interface Save{void save();void cancel();}
 static int dp(Context c,int v){return Math.round(v*c.getResources().getDisplayMetrics().density);}
 static LinearLayout col(Context c){LinearLayout l=new LinearLayout(c);l.setOrientation(LinearLayout.VERTICAL);return l;}
 static void label(LinearLayout p,String text){TextView v=new TextView(p.getContext());v.setText(text);p.addView(v);}
 static EditText num(LinearLayout p,String title,String value){label(p,title);EditText e=new EditText(p.getContext());e.setSingleLine(true);e.setInputType(InputType.TYPE_CLASS_NUMBER|InputType.TYPE_NUMBER_FLAG_DECIMAL|InputType.TYPE_NUMBER_FLAG_SIGNED);e.setText(value);e.setContentDescription(title);p.addView(e);return e;}
 static double d(EditText e)throws Exception{String x=e.getText().toString().trim().replace(',','.');if(!x.matches("[+-]?(?:[0-9]{1,6}(?:\\.[0-9]{1,5})?|\\.[0-9]{1,5})"))throw new IllegalArgumentException("Uzupełnij wszystkie liczby.");return Double.parseDouble(x);}
 static double[] triple(EditText[] f)throws Exception{return new double[]{d(f[0]),d(f[1]),d(f[2])};}
 static Spinner pick(LinearLayout p,String title,String... options){label(p,title);Spinner s=new Spinner(p.getContext());ArrayAdapter<String> a=new ArrayAdapter<>(p.getContext(),android.R.layout.simple_spinner_item,options);a.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);s.setAdapter(a);s.setContentDescription(title);p.addView(s);return s;}
 static EditText[] coords(LinearLayout p,String title,String[] defaults){EditText[] e=new EditText[3];String[] axes={"X","Y","Z"};for(int i=0;i<3;i++)e[i]=num(p,title+" "+axes[i]+" (cm)",defaults[i]);return e;}
 static final class PartRow{
  final LinearLayout root, dims;final Spinner operation,shape;final EditText[] values,center;final TextView instructions;
  PartRow(Context c,boolean base){root=col(c);label(root,base?"Bryła początkowa":"Kolejna bryła");
   operation=base?null:pick(root,"Działanie","Dodaj do modelu","Wytnij z modelu","Zostaw część wspólną");
   shape=pick(root,"Kształt","Prostopadłościan","Kula","Walec / stożek");
   instructions=new TextView(c);root.addView(instructions);dims=col(c);root.addView(dims);
   values=new EditText[]{num(dims,"Wymiar A (cm)",base?"40":"10"),num(dims,"Wymiar B (cm)",base?"40":"10"),num(dims,"Wymiar C (cm)",base?"40":"10")};
   center=coords(root,"Środek",new String[]{"0","0","0"});
   shape.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener(){
    public void onNothingSelected(android.widget.AdapterView<?> a){}
    public void onItemSelected(android.widget.AdapterView<?> a,View v,int which,long id){
      instructions.setText(which==0?"A = szerokość X, B = głębokość Y, C = wysokość Z.":which==1?"A = promień kuli. Pozostałe nienależące pola są ignorowane.":"A = wysokość, B = promień dolny, C = promień górny (0 tworzy stożek).");
      values[1].setEnabled(which!=1);values[2].setEnabled(which!=1);
    }
   });
  }
  GeometryTypedPlan070.Part read()throws Exception{
   GeometryTypedPlan070.Form f=GeometryTypedPlan070.Form.values()[shape.getSelectedItemPosition()];
   GeometryTypedPlan070.Op op=operation==null?GeometryTypedPlan070.Op.BASE:GeometryTypedPlan070.Op.values()[operation.getSelectedItemPosition()+1];
   double[] ds=f==GeometryTypedPlan070.Form.SPHERE?new double[]{d(values[0]),0,0}:triple(values);
   return new GeometryTypedPlan070.Part(f,op,ds,triple(center));
  }
 }
 static final class RayRow{
  final LinearLayout root;final EditText[] origin;final Spinner mode;final EditText dist;
  RayRow(Context c){root=col(c);origin=coords(root,"Początek pionowej kontroli",new String[]{"0","0","50"});mode=pick(root,"Co ma być pod punktem?","Pierwsza powierzchnia","Wolny przelot");dist=num(root,"Oczekiwana odległość do powierzchni (cm)","30");}
  GeometryTypedPlan070.Check read()throws Exception{double[] p=triple(origin);boolean clear=mode.getSelectedItemPosition()==1;return new GeometryTypedPlan070.Check(p[0],p[1],p[2],clear,clear?0:d(dist));}
 }
 static void show(Activity c,Listener listener){show(c,listener,()->{});}
 static void show(Activity c,Listener listener,Runnable dismissed){
  LinearLayout form=col(c);form.setPadding(dp(c,16),dp(c,10),dp(c,16),dp(c,12));ScrollView scroll=new ScrollView(c);scroll.addView(form);
  label(form,"Łącz dowolne proste bryły. Wymiary i położenie w cm, Z = wysokość. Powierzchnie muszą tworzyć jeden zamknięty model.");
  LinearLayout parts=col(c);form.addView(parts);List<PartRow> rows=new ArrayList<>();PartRow base=new PartRow(c,true);rows.add(base);parts.addView(base.root);
  Button add=new Button(c),remove=new Button(c);add.setText("Dodaj kolejną bryłę");remove.setText("Usuń ostatnią bryłę");form.addView(add);form.addView(remove);
  add.setOnClickListener(v->{if(rows.size()<6){PartRow r=new PartRow(c,false);rows.add(r);parts.addView(r.root);}});
  remove.setOnClickListener(v->{if(rows.size()>1){PartRow r=rows.remove(rows.size()-1);parts.removeView(r.root);}});
  label(form,"Materiał — kolor konstrukcji; bez tekstury i realistycznego renderu.");
  EditText r=num(form,"Czerwony (0–100%)","37"),g=num(form,"Zielony (0–100%)","52"),b=num(form,"Niebieski (0–100%)","63"),metal=num(form,"Metaliczność (0–100%)","12"),rough=num(form,"Szorstkość (0–100%)","70");
  label(form,"Jakie dokładnie granice ma mieć gotowy model? Ustaw skrajne punkty po wszystkich działaniach.");
  EditText[] lo=coords(form,"Najniższy punkt",new String[]{"-20","-20","-20"}),hi=coords(form,"Najwyższy punkt",new String[]{"20","20","20"});EditText holes=num(form,"Liczba otworów przelotowych","0");
  label(form,"Sprawdź powierzchnię lub przelot pionowo w dół od punktu powyżej modelu. To dodatkowa kontrola rzeczywistego wyniku.");
  LinearLayout rays=col(c);form.addView(rays);List<RayRow> rayRows=new ArrayList<>();RayRow first=new RayRow(c);rayRows.add(first);rays.addView(first.root);
  Button ar=new Button(c),rr=new Button(c);ar.setText("Dodaj kontrolę");rr.setText("Usuń ostatnią kontrolę");form.addView(ar);form.addView(rr);
  ar.setOnClickListener(v->{if(rayRows.size()<8){RayRow q=new RayRow(c);rayRows.add(q);rays.addView(q.root);}});rr.setOnClickListener(v->{if(rayRows.size()>1)rays.removeView(rayRows.remove(rayRows.size()-1).root);});
  TextView error=new TextView(c);form.addView(error);
  AlertDialog dialog=new AlertDialog.Builder(c).setTitle("Model 3D – lokalny warsztat (test)").setView(scroll).setNegativeButton("Anuluj",null).setPositiveButton("Sprawdź plan",null).create();
  dialog.setOnShowListener(v->dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(w->{
   try{List<GeometryTypedPlan070.Part> ps=new ArrayList<>();for(PartRow row:rows)ps.add(row.read());List<GeometryTypedPlan070.Check> checks=new ArrayList<>();for(RayRow row:rayRows)checks.add(row.read());
    double h=d(holes);if(h!=Math.rint(h))throw new IllegalArgumentException("Podaj całkowitą liczbę otworów.");
    GeometryTypedPlan070 plan=new GeometryTypedPlan070(ps,new double[]{d(r)/100,d(g)/100,d(b)/100,d(metal)/100,d(rough)/100},triple(lo),triple(hi),(int)h,checks);
    dialog.dismiss();listener.ready(plan);
   }catch(Exception e){error.setText("Nie potwierdziłem planu. Sprawdź wymiary, położenie i warunki kontroli.");}
  }));dialog.setOnDismissListener(v->dismissed.run());dialog.show();
 }
 /** Review actual PNG generated from already verified GLB. No save until distinct UI action. */
 static void preview(Activity c,byte[] png,String summary,Save action){preview(c,png,summary,action,null);}
 static void preview(Activity c,byte[] png,String summary,Save action,Runnable revise){
  if(png==null||png.length<8||png.length>2*1024*1024||summary==null||summary.length()>8000){action.cancel();return;}
  BitmapFactory.Options opt=new BitmapFactory.Options();opt.inJustDecodeBounds=true;BitmapFactory.decodeByteArray(png,0,png.length,opt);
  if(opt.outWidth!=256||opt.outHeight!=256){action.cancel();return;}Bitmap bitmap=BitmapFactory.decodeByteArray(png,0,png.length);
  if(bitmap==null){action.cancel();return;}LinearLayout form=col(c);ImageView image=new ImageView(c);image.setContentDescription("Zweryfikowana geometria modelu 3D");image.setImageBitmap(bitmap);image.setAdjustViewBounds(true);form.addView(image);label(form,summary+"\nPodgląd geometrii, nie zdjęcie.");
  ScrollView scroll=new ScrollView(c);scroll.addView(form);final boolean[] chosen={false};
  AlertDialog.Builder builder=new AlertDialog.Builder(c).setTitle("Zweryfikowany model 3D").setView(scroll).setNegativeButton("Odrzuć",null).setPositiveButton("Zapisz GLB…",(d,w)->{if(!chosen[0]){chosen[0]=true;action.save();}});if(revise!=null)builder.setNeutralButton("Zmień część",(d,w)->{if(!chosen[0]){chosen[0]=true;revise.run();}});AlertDialog dialog=builder.create();
  dialog.setOnDismissListener(d->{image.setImageDrawable(null);bitmap.recycle();if(!chosen[0])action.cancel();});dialog.show();
 }
}
