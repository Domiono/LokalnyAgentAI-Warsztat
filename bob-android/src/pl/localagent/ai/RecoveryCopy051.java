package pl.localagent.ai;
import java.io.*;
import java.util.Locale;
import java.text.Normalizer;
import java.nio.charset.StandardCharsets;
import java.util.zip.*;
/** Export only a separate archive. Never writes the project or sends it to a model. */
final class RecoveryCopy051 {
 static boolean requested(String text){
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceAll("(?<![ .!?])[ .!?]+$","");
  return t.matches("(?:prosze )?(?:pobierz|zapisz|wyeksportuj|odzyskaj) (?:mi )?(?:kopie ostatniej poprawki|kopie ostatniej zmiany|kopie oryginalnego pliku|kopie odzyskiwania)");
 }
 static byte[] archive(Undo050.Record r,String project)throws Exception{
  if(r==null)throw new IOException("Nie ma zachowanej kopii ostatniego zapisu.");
  if(!r.project.equals(project))throw new IOException("Kopia dotyczy innego projektu. Wybierz właściwy folder.");
  if(r.original.length>Undo050.LIMIT||r.path.isEmpty()||r.path.length()>512||r.path.contains("\n")||r.path.contains("\r"))throw new IOException("Nieprawidłowa kopia.");
  String header="Bob AI — kopia sprzed ostatniej zmiany\nPlik w projekcie: "+r.path+"\nSHA-256 oryginału: "+Undo050.sha(r.original)+"\nStan ostatniego zapisu: "+(r.verified?"potwierdzony":"niepotwierdzony")+"\nOryginał jest w pliku oryginal.txt. To oddzielna kopia, nie automatyczne cofnięcie.\nSprawdź ją przed ręcznym przywróceniem projektu.\n";
  ByteArrayOutputStream buf=new ByteArrayOutputStream();
  try(ZipOutputStream zip=new ZipOutputStream(buf)){
   zip.putNextEntry(new ZipEntry("oryginal.txt"));zip.write(r.original);zip.closeEntry();
   zip.putNextEntry(new ZipEntry("DO-ODZYSKANIA.txt"));zip.write(header.getBytes(StandardCharsets.UTF_8));zip.closeEntry();
  }
  byte[] bytes=buf.toByteArray();if(bytes.length>100000)throw new IOException("Kopia przekracza dozwolony rozmiar.");return bytes;
 }
}
