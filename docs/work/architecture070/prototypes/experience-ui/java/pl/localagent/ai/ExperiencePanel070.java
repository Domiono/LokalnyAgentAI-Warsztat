package pl.localagent.ai;
import android.app.*;import android.widget.*;import android.view.*;
import java.util.*;
import static pl.localagent.ai.Portable070.*;
/** Optional host UI component. Caller must attach only after native gate;
 *  bridge callbacks run serially off UI thread, then deliver only current generation.
 *  Existing memory views and storage untouched. */
final class ExperiencePanel070 {
 interface Bridge{
  void list(java.util.function.Consumer<Map<String,Object>> done);
  void manage(String id,String action,java.util.function.Consumer<Boolean> done);
  void learn(java.util.function.Consumer<String> done);
  void close(); // invalidate offers and pending host view on project switch/lifecycle
 }
 final Activity activity;final LinearLayout box;final Bridge bridge;final boolean enabled;
 boolean busy,closed;long generation;
 ExperiencePanel070(Activity a,LinearLayout parent,Bridge b,boolean gate){
  activity=a;bridge=b;enabled=gate;box=new LinearLayout(a);box.setOrientation(LinearLayout.VERTICAL);
  if(gate){parent.addView(box);refresh();}
 }
 void close(){closed=true;generation++;if(enabled){bridge.close();box.removeAllViews();box.setVisibility(View.GONE);}}
 void line(String s){TextView v=new TextView(activity);v.setText(s);box.addView(v);}
 void button(String s,Runnable run){Button v=new Button(activity);v.setText(s);v.setOnClickListener(x->{if(!busy&&!closed)run.run();});box.addView(v);}
 void refresh(){if(!enabled||closed||busy)return;busy=true;long g=++generation;bridge.list(m->activity.runOnUiThread(()->{
  if(closed||g!=generation)return;busy=false;render(m);
 }));}
 void render(Map<String,Object> m){
  box.removeAllViews();line("Zapamiętane sprawdzone metody · tylko ten projekt");
  if(m==null||!"ready".equals(m.get("state"))){line("Pamięć metod niedostępna. Nie usunięto żadnych wpisów.");button("Sprawdź ponownie",this::refresh);return;}
  try{
   List<Object> rows=arr(m.get("rows"));if(rows.isEmpty())line("Brak zapisanych metod w tym projekcie.");
   for(Object x:rows){Map<String,Object> row=obj(x);String id=s(row,"id"),status=s(row,"status");
    if(!sha(id))throw new IllegalArgumentException("id");
    String state="active".equals(status)?"Aktywna":"expired".equals(status)?"Wygasła":"revoked".equals(status)?"Wyłączona":"Nieprawidłowy zegar";
    TextView title=new TextView(activity);title.setText("Metoda "+id.substring(0,12)+" · "+state+" · do "+new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm",Locale.getDefault()).format(new Date(Math.multiplyExact(n(row,"expires"),1000L))));title.setContentDescription("Metoda "+id+" · "+state);box.addView(title);
    if(!"revoked".equals(status))button("Wyłącz metodę "+id.substring(0,12),()->confirmManage(id,"revoke"));
    button("Usuń metodę "+id.substring(0,12),()->confirmManage(id,"delete"));
   }
  }catch(Exception e){box.removeAllViews();line("Nie można odczytać pamięci metod. Nie zmieniono danych.");}
  button("Odśwież",this::refresh);
 }
 void confirmManage(String id,String action){
  long g=generation;
  new AlertDialog.Builder(activity).setTitle("delete".equals(action)?"Usunąć zapamiętaną metodę?":"Wyłączyć zapamiętaną metodę?")
   .setMessage("Dotyczy tylko tej metody w bieżącym projekcie. Pliki projektu i rozmowy pozostaną bez zmian.")
   .setNegativeButton("Anuluj",null).setPositiveButton("Potwierdź",(d,w)->{
    if(closed||busy||g!=generation)return;busy=true;bridge.manage(id,action,ok->activity.runOnUiThread(()->{
     if(closed||g!=generation)return;busy=false;Toast.makeText(activity,ok?"Zmieniono pamięć metod.":"Nie zmieniono pamięci. Sprawdź aktualny projekt.",Toast.LENGTH_SHORT).show();refresh();
    }));
   }).show();
 }
 void showOffer(Map<String,Object> offer){
  if(!enabled||closed||busy||offer==null||!"confirm".equals(offer.get("state")))return;
  long g=++generation;
  try{
   new AlertDialog.Builder(activity).setTitle("Zapamiętać tę sprawdzoną metodę?")
    .setMessage("Odczyty: "+n(offer,"reads")+", sprawdzenia: "+n(offer,"checks")+". Przez 30 dni Bob może proponować ponowne użycie w tym projekcie. Nie zapisuje wyników ani nazw plików i nie uruchamia zadań sam.")
    .setNegativeButton("Nie", (d,w)->bridge.close()).setOnCancelListener(d->bridge.close())
    .setPositiveButton("Zapamiętaj",(d,w)->{
     if(closed||busy||g!=generation)return;busy=true;bridge.learn(id->activity.runOnUiThread(()->{
      if(closed||g!=generation)return;busy=false;Toast.makeText(activity,id!=null?"Zapamiętano metodę.":"Nie zapamiętano: sprawdzenie nie jest już aktualne.",Toast.LENGTH_SHORT).show();refresh();
     }));
    }).show();
  }catch(Exception e){bridge.close();}
 }
}
