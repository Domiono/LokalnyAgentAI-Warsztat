package pl.localagent.ai;
import java.nio.charset.StandardCharsets;import org.json.*;
public final class TestNaturalChart069{
 static byte[] bytes(String s){return s.getBytes(StandardCharsets.UTF_8);}
 public static void main(String[] args)throws Exception{
  JSONObject prior=new JSONObject().put("kind","project_read");
  String[] q={"Zrób wykres z Dane.csv","Pokaż mi to na wykresie","Przedstaw Dane.csv na wykresie","Zrob wykres sum z Dane.csv","Pokaż sumy na wykresie"};
  for(String s:q){NaturalChart069.Request r=NaturalChart069.request(s,prior);if(r==null||"hold".equals(r.mode))throw new AssertionError(s);}
  if(NaturalChart069.request("Zrób wykres z Dane.csv i wyślij",prior)==null||!"hold".equals(NaturalChart069.request("Zrób wykres z Dane.csv i wyślij",prior).mode))throw new AssertionError("mixed");
  if(NaturalChart069.request("Zrób wykres temperatury",prior)!=null)throw new AssertionError("unrelated");
  if(NaturalChart069.request("Zrób wykres sum kolumny Kwota według kolumny Kategoria w pliku Dane.csv",prior)!=null)throw new AssertionError("legacy");
  JSONArray options=NaturalChart069.candidates(bytes("Kategoria,Kwota\nA,10\nB,20\nA,5\n")).options;
  if(options.length()!=1||!"Kwota".equals(options.getJSONArray(0).getString(0))||!options.getJSONArray(0).getBoolean(2))throw new AssertionError(options.toString());
  options=NaturalChart069.candidates(bytes("IdKlienta,Rodzaj,Kwota\n123,A,10\n456,B,20")).options;
  if(options.length()!=1||!"Kwota".equals(options.getJSONArray(0).getString(0))||options.getJSONArray(0).getBoolean(2))throw new AssertionError(options.toString());
  for(String x:new String[]{"Id,Kategoria\n1,A\n2,B","Email,Kwota\na@example.com,10","Kategoria,Kwota\nA,=1+3","Kategoria,Kwota\nA,3,7","Kwota,kwota,Kategoria\n1,2,A","Kategoria,Kwota\nA,3\nB,"}){
   boolean held=false;try{NaturalChart069.candidates(bytes(x));}catch(Exception e){held=true;}if(!held)throw new AssertionError(x);
  }
  System.out.println("PASS Android natural chart requests, evidence choices and safe hold");
 }
}
