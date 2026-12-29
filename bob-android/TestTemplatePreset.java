package pl.localagent.ai;
import org.json.*;
public final class TestTemplatePreset {
 public static void main(String[] args)throws Exception{
  String[] nouns={"ławki","stołka","stołu","skrzyni","donicy","słupka","latarni","ogrodzenia","szafki"};
  String[] kinds={"bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet"};
  for(int i=0;i<nouns.length;i++){JSONObject r=TemplatePreset.parse("Zrób mi model 3D "+nouns[i]);if(r==null||!r.getString("name").equals(kinds[i]))throw new AssertionError(nouns[i]);}
  JSONObject red=TemplatePreset.parse("Wygeneruj model 3D czerwonej metalowej ławki");if(red==null||!red.getJSONArray("materials").getJSONObject(0).getString("texture").equals("metal"))throw new AssertionError();
  for(String q:new String[]{"Zrób model 3D ławki i stołu","Zrób model 3D ławki szerokiej na 2 m","Zrób model 3D ławki bez oparcia","Czy masz model 3D ławki?","Zrób model 3D człowieka","Zrób model 3D ławki z poufnymi danymi"})if(TemplatePreset.parse(q)!=null)throw new AssertionError(q);
  System.out.println("PASS: nine deterministic prop presets and strict rejection");
 }
}
