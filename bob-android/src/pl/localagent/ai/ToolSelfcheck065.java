package pl.localagent.ai;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.json.*;

/** Smoke test of real local modules with fixed synthetic inputs only. */
final class ToolSelfcheck065 {
 static boolean request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  return Arrays.asList("sprawdz czy twoje narzedzia dzialaja","sprawdz swoje narzedzia","uruchom autotest narzedzi",
                       "sprawdz dzialanie lokalnych narzedzi","sprawdz sprawnosc narzedzi").contains(t);
 }
 interface Check {void run()throws Exception;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException("synthetic smoke assertion");}
 static boolean rejected(Check c){try{c.run();return false;}catch(Exception e){return true;}}
 static void calculations()throws Exception{
  need("72 km/h = 20 m/s.".equals(Units058.run("Przelicz 72 km/h na m/s")));
  need(Units058.run("Przelicz -1 K na °C").contains("poniżej zera absolutnego"));
  need(Calendar058.run("Ile dni od 2024-02-28 do 2024-03-01").contains("2 dni."));
  need("Nieprawidłowa data kalendarzowa.".equals(Calendar058.run("Jaki dzień tygodnia 2023-02-29")));
 }
 static void codeProbe()throws Exception{
  String src="def koszt(a,b):\n    return a*b+3\n";
  double[][] rows={{2,4,11},{0,5,3},{3,4,15}};
  need(FunctionProbe059.check("test.py",src,rows).ok==3);
  need(FunctionProbe059.check("test.py",src.replace("a*b","a+b"),rows).ok==0);
  need(rejected(()->FunctionProbe059.check("test.py","import os\n"+src,rows)));
 }
 static String spec(byte[] raw)throws Exception{
  String s=new String(raw,StandardCharsets.UTF_8);int start=s.indexOf("const spec=");
  need(start>=0&&s.contains("default-src 'none'"));start+="const spec=".length();
  int end=s.indexOf(';',start);need(end>start);return s.substring(start,end);
 }
 static void htmlBuild()throws Exception{
  CalculatorApp064.Result c=CalculatorApp064.build("cena razy ilość minus rabat");
  JSONObject calc=new JSONObject(spec(c.raw));need(c.names.equals(Arrays.asList("cena","ilosc","rabat")));
  JSONArray ops=calc.getJSONArray("ops");
  need(ops.toString().equals("[[\"v\",0],[\"v\",1],[\"o\",\"*\"],[\"v\",2],[\"o\",\"-\"]]"));
  need(rejected(()->CalculatorApp064.build("eval(x)")));
  FormApp064.Result f=FormApp064.build("Nazwa (tekst), Ilość (liczba), Data (data)");
  JSONArray fields=new JSONArray(spec(f.raw));
  need(fields.length()==3&&fields.getJSONObject(0).getString("type").equals("tekst")&&
       fields.getJSONObject(1).getString("type").equals("liczba")&&fields.getJSONObject(2).getString("type").equals("data"));
  need(rejected(()->FormApp064.build("<script> (tekst)")));
 }
 static void geometry(File cache)throws Exception{
  List<String[]> rows=Arrays.asList(new String[]{"box","base","50","40","5","0","0","0","808080"},
                                  new String[]{"box","top","20","20","30","0","0","5","285bb8"});
  JSONObject r=AbsoluteModel064.recipe(rows);byte[] glb=SketchGlb060.build(r);
  File f=File.createTempFile("selfcheck065-",".glb",cache);
  try{
   try(FileOutputStream out=new FileOutputStream(f)){out.write(glb);}
   GlbScene060.Metrics metrics=new GlbScene060.Metrics();
   try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),null,null,metrics);}
   need(metrics.triangles==24&&metrics.dims.length==3&&Math.abs(metrics.dims[0]-.5)<1e-6&&Math.abs(metrics.dims[1]-.35)<1e-6&&Math.abs(metrics.dims[2]-.4)<1e-6);
  }finally{if(!f.delete())throw new IOException("temporary cleanup");}
  List<String[]> overlap=Arrays.asList(rows.get(0),new String[]{"box","top","20","20","30","0","0","0","285bb8"});
  need(rejected(()->AbsoluteModel064.recipe(overlap)));
 }
 static void evidence()throws Exception{
  JSONObject row=new JSONObject().put("kind","web").put("excerpts",new JSONArray().put("Silnik Alfa supports Android.").put("Silnik Alfa does not support Windows.").put("Silnik Alfa supports Linux."))
      .put("citation_indexes",new JSONArray().put(0).put(1));
  List<String[]> a=ResearchPlatform064.claims(row,"Silnik Alfa","Android"),w=ResearchPlatform064.claims(row,"Silnik Alfa","Windows");
  need(a.size()==1&&Arrays.equals(a.get(0),new String[]{"yes","Silnik Alfa supports Android."}));
  need(w.size()==1&&Arrays.equals(w.get(0),new String[]{"no","Silnik Alfa does not support Windows."}));
  need(ResearchPlatform064.claims(row,"Silnik Alfa","Linux").isEmpty());
  row.getJSONArray("excerpts").put(0,"Silnik Alfa mentions Android in its documentation.");
  need(ResearchPlatform064.claims(row,"Silnik Alfa","Android").isEmpty());
 }
 static void localMemory()throws Exception{
  PersonalMemory.Result saved=PersonalMemory.applyStored("[]",PersonalMemory.command("Zapamiętaj że mam na imię Ada"));
  need(saved.notes!=null&&saved.notes.length()==1&&saved.notes.getString(0).equals("mam na imię Ada"));
  PersonalMemory.Result fixed=PersonalMemory.applyStored(saved.notes.toString(),PersonalMemory.command("Zamiast mam na imię Ada, zapamiętaj że mam na imię Ewa"));
  need(fixed.notes!=null&&fixed.notes.length()==1&&fixed.notes.getString(0).equals("mam na imię Ewa")&&fixed.resetContext);
  need(PersonalMemory.applyStored(fixed.notes.toString(),PersonalMemory.command("Zapamiętaj że hasło to przykładowy-ciąg")).notes==null);
 }
 static String run(File cache){
  String[] labels={"Kalendarz i jednostki","Bezpieczne próby liczbowe kodu","Generowanie HTML i walidacja pól (bez uruchamiania strony)",
   "Tworzenie i odczyt geometrii GLB","Ocena zachowanych deklaracji źródłowych","Korekta pamięci i filtr poufnych wpisów"};
  Check[] checks={ToolSelfcheck065::calculations,ToolSelfcheck065::codeProbe,ToolSelfcheck065::htmlBuild,()->geometry(cache),ToolSelfcheck065::evidence,ToolSelfcheck065::localMemory};
  return check(labels,checks);
 }
 static String check(String[] labels,Check[] checks){
  long began=System.nanoTime();int passed=0;List<String> results=new ArrayList<>();
  for(int i=0;i<checks.length;i++){
   boolean ok;try{checks[i].run();ok=true;}catch(Exception e){ok=false;}
   if(ok)passed++;results.add((ok?"OK: ":"BŁĄD: ")+labels[i]);
  }
  return "Autotest lokalnych narzędzi: "+passed+"/"+checks.length+" obszarów. Czas: "+String.format(Locale.ROOT,"%.1f",(System.nanoTime()-began)/1e9)+" s.\n"+String.join("\n",results)
   +"\nTo mała próba funkcji na danych syntetycznych, nie test modelu, internetu ani całego projektu. Nie odczytałem prywatnych plików i nie zapisałem zmian.";
 }
}
