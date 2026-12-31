package pl.bob.timer;
import android.app.Activity;import android.os.*;import android.content.*;import android.provider.Settings;
import android.view.*;import android.widget.*;import java.io.*;import java.nio.charset.StandardCharsets;import java.util.*;import org.json.*;
public final class TimerActivity extends Activity {
 private final Handler ui=new Handler(Looper.getMainLooper());
 private final ArrayList<TimerRules> clocks=new ArrayList<>();private final ArrayList<String> labels=new ArrayList<>();
 private TextView reading,status;private Button start,pause,reset;private Spinner picker;private SharedPreferences prefs;private int selected=0,boot=-1;private boolean ready=false,storageFailed=false,rebootPause=false;
 private final Runnable tick=new Runnable(){public void run(){refresh();if(ready)ui.postDelayed(this,200);}};
 private long now(){return SystemClock.elapsedRealtime();}
 private TextView text(String value,int sp){TextView v=new TextView(this);v.setText(value);v.setTextSize(sp);v.setPadding(8,12,8,12);return v;}
 private Button button(String value){Button b=new Button(this);b.setText(value);b.setAllCaps(false);return b;}
 @Override public void onCreate(Bundle b){super.onCreate(b);
  try{
   byte[] raw;try(InputStream in=getAssets().open("spec.json");ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] buf=new byte[512];int n;while((n=in.read(buf))!=-1){if(out.size()+n>4096)throw new IOException();out.write(buf,0,n);}raw=out.toByteArray();}
   JSONArray a=new JSONArray(new String(raw,StandardCharsets.UTF_8));if(a.length()>8)throw new IOException();
   labels.add("Stoper");clocks.add(new TimerRules(TimerRules.MAX));
   for(int i=0;i<a.length();i++){JSONObject p=a.getJSONObject(i);String label=p.getString("label");int sec=p.getInt("seconds");if(sec<1||sec>86400||label.isEmpty()||label.length()>48)throw new IOException();labels.add(label);clocks.add(new TimerRules(sec*1000L));}
   try{boot=Settings.Global.getInt(getContentResolver(),Settings.Global.BOOT_COUNT,-1);}catch(Exception ignored){}
   prefs=getSharedPreferences("timer",MODE_PRIVATE);int prev=prefs.getInt("boot",-2);boolean same=boot>=0&&prev==boot;long n=now();
   for(int i=0;i<clocks.size();i++){TimerRules t=clocks.get(i);boolean run=prefs.getBoolean("run"+i,false);if(run&&!same)rebootPause=true;try{t.restore(prefs.getLong("accrued"+i,0),prefs.getLong("origin"+i,0),run,n,same);}catch(Exception invalid){t.reset();rebootPause=true;}}
   selected=Math.max(0,Math.min(clocks.size()-1,prefs.getInt("selected",0)));
   // At most one running clock is persisted. Resolve corrupted persisted state without running two.
   for(int i=0;i<clocks.size();i++)if(i!=selected&&clocks.get(i).running){clocks.get(i).pause(n);rebootPause=true;}
   LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);box.setPadding(24,56,24,24);
   box.addView(text("Minutnik i stoper",26));picker=new Spinner(this);ArrayList<String> choices=new ArrayList<>();choices.add("Stoper");for(int i=1;i<labels.size();i++)choices.add(labels.get(i)+" ("+clocks.get(i).display(n,true)+")");
   // Display the configured duration, not elapsed state, in preset selector.
   for(int i=1;i<choices.size();i++)choices.set(i,labels.get(i)+" ("+new TimerRules(clocks.get(i).limit).display(0,true)+")");
   ArrayAdapter<String> adapter=new ArrayAdapter<>(this,android.R.layout.simple_spinner_item,choices);adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);picker.setAdapter(adapter);picker.setSelection(selected);box.addView(picker);
   reading=text("",44);reading.setContentDescription("Czas");box.addView(reading);status=text("",17);box.addView(status);
   start=button("Start");pause=button("Pauza");reset=button("Reset");box.addView(start);box.addView(pause);box.addView(reset);box.addView(text("Czas jest liczony zegarem urządzenia. Bez alarmu w tle; po ponownym uruchomieniu telefonu trwający pomiar zostanie wstrzymany.",14));
   ScrollView scroll=new ScrollView(this);scroll.addView(box);setContentView(scroll);
   picker.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener(){public void onNothingSelected(AdapterView<?> p){}public void onItemSelected(AdapterView<?> p,View v,int pos,long id){if(!ready||pos==selected)return;if(clocks.get(selected).running){picker.setSelection(selected);return;}selected=pos;persist();refresh();}});
   start.setOnClickListener(v->{clocks.get(selected).start(now());rebootPause=false;persist();refresh();});
   pause.setOnClickListener(v->{clocks.get(selected).pause(now());persist();refresh();});
   reset.setOnClickListener(v->{clocks.get(selected).reset();rebootPause=false;persist();refresh();});
   ready=true;persist();refresh();
  } catch(Exception e){ready=false;setContentView(text("Nieprawidłowa konfiguracja minutnika.",20));}
 }
 private void persist(){if(prefs==null)return;long n=now();SharedPreferences.Editor ed=prefs.edit().putInt("boot",boot).putInt("selected",selected);
  for(int i=0;i<clocks.size();i++){TimerRules t=clocks.get(i);long elapsed=t.elapsed(n);ed.putLong("accrued"+i,elapsed).putLong("origin"+i,t.running?n:0).putBoolean("run"+i,t.running);}
  storageFailed=!ed.commit();
 }
 private void setIfChanged(TextView v,String s){if(!s.contentEquals(v.getText()))v.setText(s);}
 private void refresh(){if(!ready)return;TimerRules t=clocks.get(selected);long n=now();long e=t.elapsed(n);if(e==t.limit&&t.running){t.pause(n);persist();}
  setIfChanged(reading,t.display(n,selected!=0));setIfChanged(status,storageFailed?"Nie potwierdzono zapisu pomiaru.":rebootPause?"Pomiar wstrzymany po zmianie zegara urządzenia.":e==t.limit?"Zakończono":t.running?"Trwa pomiar":e>0?"Wstrzymano":"Gotowy");
  setIfChanged(start,e>0&&e<t.limit?"Wznów":"Start");start.setEnabled(!t.running&&e<t.limit);pause.setEnabled(t.running);picker.setEnabled(!t.running);
 }
 @Override protected void onResume(){super.onResume();if(ready){ui.removeCallbacks(tick);ui.post(tick);}}
 @Override protected void onPause(){ui.removeCallbacks(tick);if(ready)persist();super.onPause();}
 @Override protected void onDestroy(){ui.removeCallbacks(tick);ready=false;super.onDestroy();}
}
