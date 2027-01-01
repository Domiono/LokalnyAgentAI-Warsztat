package pl.localagent.ai;
import android.content.SharedPreferences;
import org.json.*;
import java.io.*;import java.nio.file.*;import java.util.*;
/** Exact Android preference pointer and bounded private import registry; not wired into shipped UI. */
final class ImportedModelSelection072 implements SafeModelImport072.Selection{
 static final String KEY="imported_model_registry072";
 static final int CAP=32;
 final SharedPreferences prefs;final File root;final String initialSelected,initialRegistry;final boolean initialLegacy,initialLegacyPresent;
 ImportedModelSelection072(File root,SharedPreferences prefs)throws Exception{
  if(root==null||!root.isDirectory()||Files.isSymbolicLink(root.toPath()))throw new IOException("Brak prywatnego katalogu modelu.");
  this.root=root.getCanonicalFile();this.prefs=prefs;
  synchronized(prefs){initialSelected=prefs.getString("selected_model",null);initialRegistry=prefs.getString(KEY,"[]");initialLegacyPresent=prefs.contains("use7b");initialLegacy=prefs.getBoolean("use7b",false);registry(initialRegistry);}
 }
 static Map<String,String> registry(String raw)throws Exception{
  if(raw==null||raw.length()>5000)throw new IOException("Nieprawidłowy rejestr importu.");
  JSONArray a=new JSONArray(raw);if(a.length()>CAP||!a.toString().equals(raw))throw new IOException("Nieprawidłowy rejestr importu.");
  Map<String,String> result=new TreeMap<>();
  for(int i=0;i<a.length();i++){
   Object v=a.get(i);if(!(v instanceof String))throw new IOException("Nieprawidłowy import.");
   String pointer=(String)v;String[] s=pointer.split(":",-1);
   if(s.length!=3||!SafeModelImport072.named(s[0])||!s[1].matches("[1-9][0-9]{0,10}")||!s[2].matches("[a-f0-9]{64}"))throw new IOException("Nieprawidłowy import.");
   long size=Long.parseLong(s[1]);if(size<24||size>SafeModelImport072.CAP||result.put(s[0],pointer)!=null)throw new IOException("Nieprawidłowy import.");
  }
  JSONArray sorted=new JSONArray();for(String p:result.values())sorted.put(p);
  if(!sorted.toString().equals(raw))throw new IOException("Niekanoniczny rejestr importu.");
  return result;
 }
 private String currentLocked()throws Exception{
  String selected=prefs.getString("selected_model",null);Map<String,String> r=registry(prefs.getString(KEY,"[]"));
  if(selected!=null&&SafeModelImport072.named(selected)){String pointer=r.get(selected);if(pointer==null)throw new IOException("Importowany wybór nie ma potwierdzonego rejestru.");return pointer;}
  return "known:"+String.valueOf(selected)+":"+prefs.contains("use7b")+":"+prefs.getBoolean("use7b",false);
 }
 public String current()throws Exception{synchronized(prefs){return currentLocked();}}
 private boolean originalLocked(){
  return Objects.equals(initialSelected,prefs.getString("selected_model",null))&&initialRegistry.equals(prefs.getString(KEY,"[]"))&&initialLegacyPresent==prefs.contains("use7b")&&initialLegacy==prefs.getBoolean("use7b",false);
 }
 public boolean compareAndSet(String expected,String next)throws Exception{synchronized(prefs){
  if(!originalLocked()||!currentLocked().equals(expected))return false;
  SafeModelImport072.Candidate c=SafeModelImport072.record(root,next);
  if(!c.file.isFile()||Files.isSymbolicLink(c.file.toPath())||!c.file.getCanonicalFile().equals(c.file)||c.file.length()!=c.size)throw new IOException("Kandydat importu niedostępny.");
  Map<String,String> rows=registry(initialRegistry);if(rows.size()>=CAP&&!rows.containsKey(c.file.getName())||rows.containsKey(c.file.getName())&&!rows.get(c.file.getName()).equals(next))throw new IOException("Nie można zmienić rejestru importu.");
  rows.put(c.file.getName(),next);JSONArray a=new JSONArray();for(String p:rows.values())a.put(p);
  if(!prefs.edit().putString(KEY,a.toString()).putString("selected_model",c.file.getName()).putBoolean("use7b",false).commit())throw new IOException("Nie potwierdzono trwałego wyboru importu.");
  if(!currentLocked().equals(next)||!prefs.getString(KEY,"").equals(a.toString()))throw new IOException("Nie potwierdzono odczytu wyboru importu.");
  return true;
 }}
 /** Any unknown/error or selected/registered name retains candidate; no automatic recovery delete. */
 public boolean discardIfUnreferenced(SafeModelImport072.Candidate c)throws Exception{synchronized(prefs){
  String name=c.file.getName();
  if(!SafeModelImport072.named(name)||!c.root.equals(root)||!c.file.getParentFile().getCanonicalFile().equals(root)||!c.file.getCanonicalFile().equals(c.file)||Files.isSymbolicLink(c.file.toPath())||c.file.length()!=c.size||name.equals(prefs.getString("selected_model",null))||registry(prefs.getString(KEY,"[]")).containsKey(name))return false;
  return Files.deleteIfExists(c.file.toPath());
 }}
 static final class Restore{
  final File selected;final String importedPointer;final boolean recordUsable;
  Restore(File f,String p,boolean usable){selected=f;importedPointer=p;recordUsable=usable;}
 }
 static Restore restore(File root,SharedPreferences prefs)throws Exception{synchronized(prefs){
  String selected=prefs.getString("selected_model",null);
  if(selected!=null&&SafeModelImport072.named(selected)){
   // Never silently fall back or trust name alone if selected custom data is missing/corrupt.
   File f=new File(root.getCanonicalFile(),selected);String pointer=null;boolean usable=false;
   try{pointer=registry(prefs.getString(KEY,"[]")).get(selected);if(pointer!=null){SafeModelImport072.Candidate c=SafeModelImport072.record(root,pointer);usable=c.file.isFile()&&!Files.isSymbolicLink(c.file.toPath())&&c.file.getCanonicalFile().equals(c.file)&&c.file.length()==c.size;}}catch(Exception ignored){}
   return new Restore(f,pointer,usable);
  }
  return new Restore(new File(root,ModelProfiles.selected(selected,prefs.getBoolean("use7b",false))),null,true);
 }}
 /** Before another import, do not accumulate unselected crash leftovers. No deletes or automatic retry.
  * Explicit recovery requires verified exact process ownership in a future controller.
  */
 void preflightNoOrphan()throws Exception{
  final Map<String,String> rows; synchronized(prefs){if(!originalLocked())throw new IOException("Wybór modelu zmienił się.");rows=registry(initialRegistry);}
  if(rows.size()>=CAP)throw new IOException("Rejestr importów pełny; pliki pozostają zachowane.");
  try(DirectoryStream<Path> ds=Files.newDirectoryStream(root.toPath())){
   int seen=0;for(Path p:ds){if(++seen>4096)throw new IOException("Nie potwierdzono prywatnego katalogu.");
    String n=p.getFileName().toString();if(n.matches("\\.import-[a-f0-9]{32}\\.part")||SafeModelImport072.named(n)&&!rows.containsKey(n))throw new IOException("Zachowano niedokończony import. Wstrzymuję następny; wybrany model pozostaje bez zmian.");
   }
  }
 }
}
