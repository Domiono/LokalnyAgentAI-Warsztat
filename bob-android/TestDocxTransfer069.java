package pl.localagent.ai;
import java.io.*;
import java.util.*;
import org.json.*;
public final class TestDocxTransfer069{
 static byte[] workflow;
 static final String A="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",B="bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";
 static void same(Object a,Object b){if(!Objects.equals(a,b))throw new AssertionError(a+" != "+b);}
 static JSONObject meta(boolean privateRepo)throws Exception{return new JSONObject().put("full_name","Domiono/LokalnyAgentAI-Warsztat").put("private",privateRepo).put("visibility","public").put("archived",false).put("disabled",false).put("default_branch","main");}
 static final class Fake implements GitHubControl.Transport{
  final String mode;final ArrayList<String> calls=new ArrayList<>();
  Fake(String mode){this.mode=mode;}
  public JSONObject call(String method,String path,JSONObject data)throws Exception{
   if(!"GET".equals(method)||data!=null)throw new AssertionError("Unexpected mutation: "+method+" "+path);
   String base="/repos/Domiono/LokalnyAgentAI-Warsztat";if(!path.startsWith(base))throw new AssertionError(path);
   String suffix=path.substring(base.length());calls.add(suffix);
   if(suffix.isEmpty())return meta("private".equals(mode));
   if(suffix.equals("/actions/workflows/bob-docx-workshop069.yml")){
    if("missing".equals(mode))throw new IOException("synthetic 404");
    return new JSONObject().put("id",8123).put("name",DocxTransfer069.WORKFLOW_NAME).put("path","wrong_workflow".equals(mode)?".github/workflows/other.yml":DocxTransfer069.WORKFLOW).put("state","active");
   }
   if(suffix.equals("/git/ref/heads/main"))return new JSONObject().put("ref","refs/heads/main").put("object",new JSONObject().put("sha",A));
   if(suffix.equals("/git/ref/heads/"+DocxTransfer069.REF))return new JSONObject().put("ref","refs/heads/"+DocxTransfer069.REF).put("object",new JSONObject().put("sha",B));
   if(suffix.startsWith("/contents/"+DocxTransfer069.WORKFLOW+"?ref=")){
    byte[] raw=workflow;
    if("changed_default".equals(mode)&&suffix.endsWith(A)||"changed_dev".equals(mode)&&suffix.endsWith(B))raw=Arrays.copyOf(workflow,workflow.length+1);
    return new JSONObject().put("path",DocxTransfer069.WORKFLOW).put("type","file").put("encoding","base64").put("size",raw.length).put("content",Base64.getEncoder().encodeToString(raw));
   }throw new AssertionError("Unexpected GET "+suffix);
  }
 }
 static final GitHubControl.Store STORE=new GitHubControl.Store(){
  public JSONArray branches(String repo){throw new AssertionError("unrelated journal read");}
  public JSONArray runs(String repo){throw new AssertionError("unrelated journal read");}
  public void saveBranch(String repo,JSONObject row){throw new AssertionError("no branch");}
  public void saveRun(String repo,JSONObject row){throw new AssertionError("no run");}
 };
 static void readiness(String mode,String expected)throws Exception{
  Fake f=new Fake(mode);GitHubControl session=new GitHubControl("Domiono","LokalnyAgentAI-Warsztat",f,STORE);
  same(session.docxReadiness069(),expected);
  if("ready".equals(mode))same(f.calls,Arrays.asList("","","/actions/workflows/bob-docx-workshop069.yml","/git/ref/heads/main","/contents/"+DocxTransfer069.WORKFLOW+"?ref="+A,"/git/ref/heads/"+DocxTransfer069.REF,"/contents/"+DocxTransfer069.WORKFLOW+"?ref="+B));
 }
 public static void main(String[] args)throws Exception{
  workflow=java.nio.file.Files.readAllBytes(new File(args[0]).toPath());
  same(ArtifactPhoto.sha(workflow),DocxTransfer069.WORKFLOW_SHA);
  JSONObject p=new JSONObject().put("kind","docx_program069").put("source_sha",DocxProgram069.SHA).put("archive_sha",DocxProgram069.SHA).put("build_state","source_ready");
  int cases=0;
  same(DocxTransfer069.request("Jak przenieść ten program na komputer?",p),"transfer");cases++;
  same(DocxTransfer069.request("Skopiuj źródła do Windowsa",p),"transfer");cases++;
  same(DocxTransfer069.request("Przenieś czytnik DOCX na PC",null),"missing");cases++;
  same(DocxTransfer069.request("Wczytaj ZIP czytnika DOCX z telefonu",null),"import");cases++;
  same(DocxTransfer069.request("Zaimportuj plik ZIP czytnika DOCX z poprzedniego telefonu",null),"import");cases++;
  same(DocxTransfer069.request("Zaimportuj projekt czytnika DOCX z Androida i przygotuj APK",null),"import_build");cases++;
  same(DocxTransfer069.request("Wczytaj ZIP z telefonu",p),"import");cases++;
  same(DocxTransfer069.request("Wczytaj ZIP z telefonu",null),null);cases++;
  same(DocxTransfer069.request("czy możesz przygotować apk przez GitHuba?",p),"remote");cases++;
  same(DocxTransfer069.request("Zbuduj APK w warsztacie GitHub",p),"remote");cases++;
  same(DocxTransfer069.request("Sprawdź czy warsztat może zbudować apk",p),"remote");cases++;
  same(DocxTransfer069.request("Zatwierdzam kompilację apk w warsztacie",p),"remote");cases++;
  same(DocxTransfer069.request("Sprawdź wynik kompilacji APK w warsztacie",p),"no_run");cases++;
  same(DocxTransfer069.request("Zbuduj APK przez GitHuba i zainstaluj",p),"hold");cases++;
  same(DocxTransfer069.request("Wczytaj ZIP czytnika DOCX z telefonu i wyślij",null),"hold");cases++;
  same(DocxTransfer069.request("Wczytaj plik DOCX",null),null);cases++;
  same(DocxTransfer069.request("Jak przenieść ten program na komputer",new JSONObject().put("kind","local_app064")),null);cases++;
  same(DocxTransfer069.request("Zbuduj APK przez GitHuba",null),null);cases++;
  same(DocxTransfer069.request("Przeczytaj plik word.docx",p),null);cases++;
  same(DocxTransfer069.request("Nie wczytuj ZIP czytnika DOCX z telefonu",null),null);cases++;

  same(DocxTransfer069.request("Uruchom APK",p),null);cases++;
  same(DocxTransfer069.request("Sprawdź wynik kompilacji APK",p),null);cases++;
  same(DocxTransfer069.request("Zatwierdzam APK",p),null);cases++;
  readiness("private",DocxTransfer069.NO_REPO);
  readiness("missing",DocxTransfer069.NOT_REGISTERED);
  readiness("wrong_workflow",DocxTransfer069.NOT_REGISTERED);
  readiness("changed_default",DocxTransfer069.NOT_REGISTERED);
  readiness("changed_dev",DocxTransfer069.UNVERIFIED);
  readiness("ready",DocxTransfer069.READY_HOLD);
  System.out.println("PASS actual Android parser "+cases+" cases and six synthetic public workshop registration checks, GET only through actual GitHubControl.");
 }
}
