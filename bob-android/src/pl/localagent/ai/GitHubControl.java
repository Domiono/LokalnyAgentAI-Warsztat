package pl.localagent.ai;

import org.json.*;
import java.util.*;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Base64;

/** Scoped GitHub session. No token persistence; all write plans require a human confirmation. */
public final class GitHubControl {
    public interface Transport { JSONObject call(String method,String path,JSONObject data) throws Exception; default byte[] artifactZip(String path)throws Exception{throw new IOException("Transport nie obsługuje podglądu obrazu.");} }
    public interface Store { JSONArray branches(String repo); JSONArray runs(String repo); void saveBranch(String repo,JSONObject row) throws Exception; void saveRun(String repo,JSONObject row) throws Exception; default JSONObject pendingDispatch(String repo){return null;} default void saveDispatch(String repo,JSONObject row)throws Exception{throw new IOException("Nie zapisano zlecenia.");}
        default boolean wasAbandoned(String repo,JSONObject row){return false;}
        default void abandonDispatch(String repo,JSONObject row)throws Exception{throw new IOException("Nie zapisano przerwania sprawdzania.");}
    }
    static final class HttpFailure extends IOException{
        final int status;HttpFailure(int code){super("GitHub HTTP "+code+". Sprawdź zakres i limit.");status=code;}
    }
    public static final class Http implements Transport {
        private final String token;
        public Http(String t){if(t==null||!t.startsWith("github_pat_")||t.length()>300||t.matches(".*\\s.*"))throw new IllegalArgumentException("Użyj fine-grained tokenu GitHub (github_pat_…).");token=t;}
        private Http(){token=null;}
        public static Http publicWorkshop(){return new Http();}
        @Override public String toString(){return "GitHub HTTP [token ukryty]";}
        @Override public JSONObject call(String method,String path,JSONObject data)throws Exception {
            TurnCeiling071.require(TurnCeiling071.Effect.REMOTE);
            if(token==null&&(!method.equals("GET")||!path.equals("/repos/Domiono/LokalnyAgentAI-Warsztat")))throw new IOException("Publiczny odczyt tylko warsztatu.");
            if(!path.startsWith("/repos/")||path.startsWith("//")||path.contains("\\"))throw new IOException("Niedozwolony adres.");
            HttpURLConnection c=(HttpURLConnection)new URL("https://api.github.com"+path).openConnection();
            c.setInstanceFollowRedirects(false);c.setConnectTimeout(token==null?7000:15000);c.setReadTimeout(token==null?7000:30000);c.setRequestMethod(method);
            if(token!=null)c.setRequestProperty("Authorization","Bearer "+token);c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("X-GitHub-Api-Version","2026-03-10");c.setRequestProperty("User-Agent","LocalAgentAndroid/0.3");
            if(data!=null){c.setDoOutput(true);c.setRequestProperty("Content-Type","application/json");try(OutputStream out=c.getOutputStream()){out.write(data.toString().getBytes(StandardCharsets.UTF_8));}}
            try{int status=c.getResponseCode();if(status<200||status>=300)throw new HttpFailure(status);
                if(status==204)return new JSONObject();
                try(InputStream in=c.getInputStream()){ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] buffer=new byte[8192];int n;while((n=in.read(buffer))!=-1){if(out.size()+n>2000000)throw new IOException("Zbyt duża odpowiedź.");out.write(buffer,0,n);}return new JSONObject(new String(out.toByteArray(),StandardCharsets.UTF_8));}
            }finally{c.disconnect();}
        }
        @Override public byte[] artifactZip(String path)throws Exception{
            TurnCeiling071.require(TurnCeiling071.Effect.REMOTE);
            if(token==null)throw new IOException("Najpierw nadaj dostęp.");
            if(!path.matches("/repos/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+/actions/artifacts/[1-9][0-9]{0,20}/zip"))throw new IOException("Niedozwolony adres archiwum.");
            HttpURLConnection c=(HttpURLConnection)new URL("https://api.github.com"+path).openConnection();
            c.setInstanceFollowRedirects(false);c.setConnectTimeout(15000);c.setReadTimeout(30000);
            c.setRequestProperty("Authorization","Bearer "+token);c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("X-GitHub-Api-Version","2026-03-10");c.setRequestProperty("User-Agent","LocalAgentAndroid/0.8");
            String location=null;
            try{int status=c.getResponseCode();if(status==200){try(InputStream in=c.getInputStream()){return ArtifactPhoto.readBounded(in,ArtifactPhoto.MAX_ZIP);}}
                if(status!=302&&status!=303&&status!=307&&status!=308)throw new IOException("Nie odczytano archiwum GitHub.");
                location=c.getHeaderField("Location");}finally{c.disconnect();}
            URI u=new URI(location==null?"":location);String host=u.getHost();
            if(!"https".equals(u.getScheme())||u.getUserInfo()!=null||u.getFragment()!=null||(u.getPort()!=-1&&u.getPort()!=443)||host==null||!(host.endsWith(".blob.core.windows.net")||host.endsWith(".actions.githubusercontent.com")||host.endsWith(".githubusercontent.com")))throw new IOException("Nieoczekiwany adres archiwum.");
            HttpURLConnection storage=(HttpURLConnection)u.toURL().openConnection();storage.setInstanceFollowRedirects(false);storage.setConnectTimeout(15000);storage.setReadTimeout(30000);storage.setRequestProperty("User-Agent","LocalAgentAndroid/0.8");
            // Signed storage URL only: never forward the GitHub Authorization header.
            try{if(storage.getResponseCode()!=200)throw new IOException("Nie pobrano pliku obrazu.");try(InputStream in=storage.getInputStream()){return ArtifactPhoto.readBounded(in,ArtifactPhoto.MAX_ZIP);}}finally{storage.disconnect();}
        }
    }
    private static void validateRepo(String s)throws IOException{if(s==null||!s.matches("[A-Za-z0-9._-]{1,100}")||s.equals(".")||s.equals(".."))throw new IOException("Nieprawidłowa nazwa repozytorium.");}
    private static String q(String s)throws Exception{return URLEncoder.encode(s,"UTF-8").replace("+","%20").replace("%2F","/");}
    private static String sha(String s)throws IOException{if(s==null||!s.matches("[0-9a-f]{40}"))throw new IOException("Nieprawidłowy SHA.");return s;}
    private static String id(String s)throws IOException{if(s==null||!s.matches("[1-9][0-9]{0,20}"))throw new IOException("Nieprawidłowy numer.");return s;}
    private static String branch(String b)throws IOException{if(b==null||!b.matches("[A-Za-z0-9_][A-Za-z0-9._/-]{0,150}")||b.contains("..")||b.contains("//")||b.endsWith("/")||b.endsWith(".")||b.endsWith(".lock"))throw new IOException("Nieprawidłowa gałąź.");return b;}
    private static String path(String p)throws IOException{
        if(p==null||p.length()>300||p.contains("\\")||p.contains(":"))throw new IOException("Niedozwolona ścieżka.");
        for(String part:p.split("/",-1)){String n=part.toLowerCase(Locale.ROOT);if(part.isEmpty()||part.startsWith(".")||n.contains("secret")||n.contains("credential")||n.contains("password")||n.contains("token")||n.contains("private_key"))throw new IOException("Niedozwolona ścieżka.");}
        if(!p.toLowerCase(Locale.ROOT).matches(".*\\.(py|js|ts|java|kt|cpp|h|c|cs|gd|json|md|txt|toml|html|css|yaml|yml)"))throw new IOException("Nieobsługiwany tekstowy typ pliku.");return p;
    }
    private static String nonce(){byte[] bytes=new byte[8];new SecureRandom().nextBytes(bytes);StringBuilder s=new StringBuilder();for(byte b:bytes)s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();}
    private final String prefix,key,base;private final boolean priv;
    private final Transport http;private final Store store;private final Map<String,JSONObject> plans=new HashMap<>();
    public GitHubControl(String owner,String repo,Transport http,Store store)throws Exception{
        validateRepo(owner);validateRepo(repo);this.http=http;this.store=store;prefix="/repos/"+owner+"/"+repo;key=(owner+"/"+repo).toLowerCase(Locale.ROOT);
        JSONObject meta=call("GET","",null);if(!meta.optString("full_name").toLowerCase(Locale.ROOT).equals(key))throw new IOException("Nie potwierdzono repozytorium.");base=branch(meta.getString("default_branch"));priv=meta.optBoolean("private");
    }
    public boolean matches(String o,String r){return (o+"/"+r).toLowerCase(Locale.ROOT).equals(key);}
    private JSONObject call(String method,String endpoint,JSONObject body)throws Exception{return http.call(method,prefix+endpoint,body);}
    public JSONObject info()throws Exception{return new JSONObject().put("repo",key).put("base",base).put("private",priv).put("branches",store.branches(key)).put("runs",store.runs(key));}
    /** Dedicated read-only availability check. Never enters plan/dispatch maps. */
    String docxReadiness069(){return DocxTransfer069.readiness(key,priv,base,new DocxTransfer069.ReadOnly(){
        public JSONObject get(String suffix)throws Exception{return call("GET",suffix,null);}
        public String head(String branch)throws Exception{return GitHubControl.this.head(branch);}
    });}
    public JSONObject checkReadiness()throws Exception{
        JSONObject meta=call("GET","",null);if(!key.equalsIgnoreCase(meta.optString("full_name")))throw new IOException("Nie potwierdzono repozytorium.");
        JSONObject read=new JSONObject().put("repo",key);
        try{JSONArray data=call("GET","/actions/workflows?per_page=30",null).optJSONArray("workflows");if(data==null)throw new IOException("Niepotwierdzona lista workflow.");int count=0;for(int i=0;i<Math.min(30,data.length());i++){JSONObject row=data.optJSONObject(i);if(row!=null&&"active".equals(row.optString("state")))count++;}read.put("workflows",count);}catch(Exception e){read.put("workflows",JSONObject.NULL);}
        return read;
    }

    private String head(String b)throws Exception{
        JSONObject o=call("GET","/git/ref/heads/"+q(branch(b)),null);if(!o.optString("ref").equals("refs/heads/"+b))throw new IOException("Niewłaściwa gałąź.");return sha(o.getJSONObject("object").getString("sha"));
    }
    private JSONObject readAt(String p,String ref)throws Exception{
        JSONObject o=call("GET","/contents/"+q(path(p))+"?ref="+sha(ref),null);
        if(!o.optString("type").equals("file")||!o.optString("encoding").equals("base64")||o.optLong("size",80001)>80000)throw new IOException("Zbyt duży plik lub nieprawidłowy typ.");
        byte[] raw=Base64.getMimeDecoder().decode(o.getString("content"));if(raw.length>80000)throw new IOException("Za duży plik.");
        return new JSONObject().put("text",new String(raw,StandardCharsets.UTF_8)).put("blob",sha(o.getString("sha")));
    }
    public String read(String p)throws Exception{return readAt(p,head(base)).getString("text");}
    public JSONObject namedWorkflow066(String path)throws Exception{
        String filename=WorkshopGenerator066.filename(path);JSONObject row;
        try{row=call("GET","/actions/workflows/"+filename,null);}
        catch(Exception e){throw WorkshopGenerator066.failure(key,path,WorkshopGenerator066.status(e));}
        if(row==null||!path.equals(row.optString("path")))throw WorkshopGenerator066.failure(key,path,"GitHub zwrócił inną ścieżkę workflow");
        if(!"active".equals(row.optString("state")))throw WorkshopGenerator066.failure(key,path,"Workflow nie jest aktywny");
        String wid;
        try{wid=id(row.optString("id"));}catch(IOException e){throw WorkshopGenerator066.failure(key,path,"Nieprawidłowy identyfikator workflow");}
        String name=row.optString("name",filename);if(name.isEmpty()||name.length()>200)name=filename;
        return new JSONObject().put("id",wid).put("path",path).put("state","active").put("name",name);
    }
    public JSONArray workflows()throws Exception{
        JSONArray in=call("GET","/actions/workflows?per_page=30",null).optJSONArray("workflows"),out=new JSONArray();
        if(in!=null)for(int i=0;i<Math.min(30,in.length());i++){JSONObject x=in.getJSONObject(i);if(x.optString("state").equals("active"))out.put(new JSONObject().put("id",x.optString("id")).put("name",x.optString("name")).put("path",x.optString("path")));}
        return out;
    }
    private JSONObject plan(String kind,JSONObject data)throws Exception{
        String id=nonce();data.put("kind",kind).put("id",id).put("repo",key);plans.put(id,data);
        JSONObject show=new JSONObject(data.toString());show.remove("content");show.remove("old");show.remove("blob");show.remove("entries");
        show.put("warning",kind.equals("file")||kind.equals("group")?"Nowa gałąź i jeden commit; możliwe uruchomienie istniejących workflow.":"Możliwe zużycie limitu, wydatki lub powiadomienia; sprawdź ustawienia GitHuba.");return show;
    }
    public JSONObject planFile(String p,String proposed,String original)throws Exception{
        path(p);if(proposed.equals(original)||proposed.getBytes(StandardCharsets.UTF_8).length>80000)throw new IOException("Brak zmian lub plik zbyt duży.");String h=head(base);JSONObject remote=readAt(p,h);if(!original.equals(remote.getString("text")))throw new IOException("Repozytorium ma inną wersję pliku. Zatrzymano.");
        return plan("file",new JSONObject().put("path",p).put("content",proposed).put("base",base).put("base_sha",h).put("blob",remote.getString("blob")).put("branch","local-agent/"+nonce()));
    }
    private JSONObject treeEntry(String tree,String path)throws Exception{
        String[] parts=path(path).split("/");String current=tree;
        for(int i=0;i<parts.length;i++){
            JSONObject obj=call("GET","/git/trees/"+sha(current),null);
            if(obj.optBoolean("truncated")||!current.equals(obj.optString("sha")))throw new IOException("Niepełne drzewo GitHub.");
            JSONArray list=obj.getJSONArray("tree");JSONObject hit=null;
            for(int j=0;j<list.length();j++){JSONObject row=list.getJSONObject(j);if(parts[i].equals(row.optString("path"))){if(hit!=null)throw new IOException("Powtórzony wpis.");hit=row;}}
            if(hit==null)throw new IOException("Nie znaleziono wpisu drzewa.");
            if(i<parts.length-1){
                if(!"tree".equals(hit.optString("type"))||!"040000".equals(hit.optString("mode")))throw new IOException("Nieprawidłowy katalog.");
                current=sha(hit.getString("sha"));
            }else{
                if(!"blob".equals(hit.optString("type"))||!Arrays.asList("100644","100755").contains(hit.optString("mode")))throw new IOException("Nie jest zwykłym plikiem Git.");
                return hit;
            }
        }
        throw new IOException("Brak wpisu.");
    }
    public JSONObject planGroup(List<GroupChanges.Change> changes)throws Exception{
        GroupChanges.validate(changes);String h=head(base);
        JSONObject c=call("GET","/git/commits/"+h,null);if(!h.equals(c.optString("sha")))throw new IOException("Niezgodny commit bazowy.");
        String tree=sha(c.getJSONObject("tree").getString("sha"));JSONArray entries=new JSONArray(),paths=new JSONArray(),review=new JSONArray();
        for(GroupChanges.Change change:changes){
            String p=path(change.path);JSONObject entry=treeEntry(tree,p),remote=readAt(p,h);
            String old=new String(change.original,StandardCharsets.UTF_8);
            if(!old.equals(remote.getString("text"))||!entry.optString("sha").equals(remote.getString("blob")))throw new IOException("Repozytorium ma inną wersję: "+p);
            String next=new String(change.replacement,StandardCharsets.UTF_8);entries.put(new JSONObject().put("path",p).put("mode",entry.getString("mode")).put("type","blob").put("content",next));paths.put(p);review.put(new JSONObject().put("path",p).put("before",old).put("after",next));
        }
        return plan("group",new JSONObject().put("entries",entries).put("paths",paths).put("review",review).put("base",base).put("base_sha",h).put("tree_sha",tree).put("branch","local-agent/"+nonce()));
    }
    private boolean knownBranch(String b){JSONArray a=store.branches(key);for(int i=0;i<a.length();i++)if(b.equals(a.optJSONObject(i).optString("branch")))return true;return false;}
    public JSONObject planDispatch(String workflow,String b)throws Exception{return planDispatch(workflow,b,null);}
    public JSONObject planDispatch(String workflow,String b,String expectedPath)throws Exception{
        id(workflow);if(!knownBranch(b))throw new IOException("Tylko gałąź utworzona przez agenta.");String title=null;
        if(expectedPath!=null){
            JSONObject match=namedWorkflow066(expectedPath);
            if(!workflow.equals(match.optString("id")))throw new IOException("Identyfikator generatora zmienił się. Nie uruchomię innego workflow.");
            title=match.getString("name");
        }else{JSONArray w=workflows();for(int i=0;i<w.length();i++)if(workflow.equals(w.getJSONObject(i).optString("id")))title=w.getJSONObject(i).optString("name");}
        if(title==null)throw new IOException("Nie znaleziono aktywnego workflow.");
        JSONObject details=new JSONObject().put("workflow_id",workflow).put("workflow",title).put("branch",b).put("head_sha",head(b));
        if(expectedPath!=null)details.put("generator_path",expectedPath);
        return plan("dispatch",details);
    }
    public JSONObject planPR(String b)throws Exception{
        if(!knownBranch(b))throw new IOException("Tylko gałąź utworzona przez agenta.");return plan("pr",new JSONObject().put("branch",b).put("base",base).put("head_sha",head(b)));
    }
    public boolean autoWorkshopPlan(String id){return AutoWorkshop.allows(key,priv,base,plans.get(id));}
    public void discard(String id){plans.remove(id);}
    private List<String> dispatchCandidates(String wid,String b,String h)throws Exception{
        id(wid);sha(h);branch(b);if(!b.matches("local-agent/[0-9a-f]{16}"))throw new IOException("Odzyskiwanie tylko na odrębnej gałęzi zadania.");
        JSONObject rows=call("GET","/actions/workflows/"+wid+"/runs?branch="+q(b)+"&event=workflow_dispatch&head_sha="+h+"&per_page=100",null);
        JSONArray array=rows.optJSONArray("workflow_runs");Object total=rows.opt("total_count");
        if(array==null||!(total instanceof Number)||((Number)total).doubleValue()!=array.length()||array.length()>100)return null;
        List<DispatchRecovery.Run> raw=new ArrayList<>();
        for(int i=0;i<array.length();i++){JSONObject row=array.optJSONObject(i);if(row==null)return null;
            raw.add(new DispatchRecovery.Run(row.optString("id"),row.optString("workflow_id"),row.optString("head_branch"),row.optString("head_sha"),row.optString("event")));
        }
        return DispatchRecovery.matches(array.length(),raw,wid,b,h);
    }
    public boolean hasPendingDispatch(){return store.pendingDispatch(key)!=null;}
    public JSONObject recoverDispatch(boolean explicit,String selected)throws Exception{
        JSONObject p=store.pendingDispatch(key);if(p==null)throw new IOException("Brak oczekującego wykonania.");
        if(p.has("run_id")){
            String rid=id(p.getString("run_id"));if(selected!=null&&!rid.equals(id(selected)))throw new IOException("Numer wykonania jest już potwierdzony.");
            return new JSONObject().put("run_id",rid);
        }
        int checks=p.optInt("checks",0);
        if(checks>=8&&!explicit&&selected==null)return new JSONObject().put("paused",true).put("candidates",new JSONArray());
        List<String> rows=null;
        try{rows=dispatchCandidates(p.getString("workflow"),p.getString("branch"),p.getString("sha"));}catch(Exception e){if(selected!=null)throw e;}
        String rid=null;
        if(selected!=null){rid=id(selected);if(rows==null||!rows.contains(rid))throw new IOException("Nie potwierdzono zgodności wskazanego wykonania.");}
        else if(rows!=null&&rows.size()==1)rid=rows.get(0);
        if(rid!=null){store.saveDispatch(key,p.put("run_id",rid));return new JSONObject().put("run_id",rid);}
        checks=Math.min(8,checks+1);store.saveDispatch(key,p.put("checks",checks));return new JSONObject().put("paused",checks>=8).put("candidates",new JSONArray(rows==null?Collections.emptyList():rows));
    }
    public void abandonDispatch()throws Exception{
        JSONObject p=store.pendingDispatch(key);if(p==null||p.has("run_id"))throw new IOException("Nie ma nieustalonego zadania do porzucenia.");store.abandonDispatch(key,p);
    }
    public JSONObject execute(String planId,String confirmation)throws Exception{return execute(planId,confirmation,false);}
    public JSONObject execute(String planId,String confirmation,boolean recoverChat)throws Exception{
        if(!"TAK".equals(confirmation))throw new IOException("Wymagane potwierdzenie.");JSONObject p=plans.remove(planId);if(p==null)throw new IOException("Propozycja wygasła albo już wykonana.");String kind=p.getString("kind"),b=branch(p.getString("branch"));
        if(kind.equals("file")){
            String h=p.getString("base_sha");if(!head(base).equals(h))throw new IOException("Baza się zmieniła. Przygotuj ponownie.");
            JSONObject ref=call("POST","/git/refs",new JSONObject().put("ref","refs/heads/"+b).put("sha",h));if(!ref.optString("ref").equals("refs/heads/"+b))throw new IOException("Nie potwierdzono gałęzi.");
            store.saveBranch(key,new JSONObject().put("branch",b).put("base",base).put("commit_sha",h));
            try{JSONObject c=call("PUT","/contents/"+q(p.getString("path")),new JSONObject().put("branch",b).put("sha",p.getString("blob")).put("message","Local Agent: reviewed change").put("content",Base64.getEncoder().encodeToString(p.getString("content").getBytes(StandardCharsets.UTF_8))));String commit=sha(c.getJSONObject("commit").getString("sha"));store.saveBranch(key,new JSONObject().put("branch",b).put("base",base).put("commit_sha",commit));return new JSONObject().put("branch",b).put("commit",commit);}
            catch(Exception e){throw new IOException("Gałąź powstała: "+b+". Nie potwierdzono zapisu. Sprawdź ją w GitHub przed powtórzeniem.");}
        }
        if(kind.equals("group")){
            String h=sha(p.getString("base_sha"));
            if(!head(base).equals(h))throw new IOException("Baza się zmieniła. Przygotuj ponownie.");
            JSONObject tree=call("POST","/git/trees",new JSONObject().put("base_tree",p.getString("tree_sha")).put("tree",p.getJSONArray("entries")));
            String treeSha=sha(tree.getString("sha"));
            JSONObject commit=call("POST","/git/commits",new JSONObject().put("message","Local Agent: reviewed multi-file change").put("tree",treeSha).put("parents",new JSONArray().put(h)));
            String cs=sha(commit.getString("sha"));
            if(!head(base).equals(h))throw new IOException("Baza się zmieniła. Nie opublikowano gałęzi.");
            try{
                JSONObject r=call("POST","/git/refs",new JSONObject().put("ref","refs/heads/"+b).put("sha",cs));
                if(!r.optString("ref").equals("refs/heads/"+b)||!r.getJSONObject("object").optString("sha").equals(cs))throw new IOException("Nie potwierdzono publikacji.");
            }catch(Exception e){throw new IOException("Nie potwierdzono publikacji gałęzi "+b+". Sprawdź GitHub przed ponowną próbą.");}
            store.saveBranch(key,new JSONObject().put("branch",b).put("base",base).put("commit_sha",cs));
            return new JSONObject().put("branch",b).put("commit",cs).put("files",p.getJSONArray("entries").length());
        }
        if(!head(b).equals(p.getString("head_sha")))throw new IOException("Gałąź się zmieniła. Przygotuj ponownie.");
        if(kind.equals("dispatch")){
            if(p.has("generator_path")&&!p.getString("workflow_id").equals(namedWorkflow066(p.getString("generator_path")).getString("id")))throw new IOException("Identyfikator generatora zmienił się. Nie uruchomię innego workflow.");
            if(hasPendingDispatch())throw new IOException("Trwa odzyskiwanie wcześniejszego zlecenia; nie ponawiaj.");
            JSONObject identity=new JSONObject().put("workflow",p.getString("workflow_id")).put("branch",b).put("sha",p.getString("head_sha"));
            if(store.wasAbandoned(key,identity))throw new IOException("Nie ponawiam porzuconego wykonania z tego commitu.");
            JSONObject pending=null;
            if(recoverChat){
                List<String> existing=dispatchCandidates(id(p.getString("workflow_id")),b,sha(p.getString("head_sha")));
                if(existing==null||!existing.isEmpty())throw new IOException("Nie potwierdzono świeżego wykonania. Nie uruchamiam ponownie.");
                pending=new JSONObject().put("workflow",p.getString("workflow_id")).put("branch",b).put("sha",p.getString("head_sha"));
                store.saveDispatch(key,pending);
            }
            try{
                JSONObject r=call("POST","/actions/workflows/"+id(p.getString("workflow_id"))+"/dispatches",new JSONObject().put("ref",b));
                if(!r.has("workflow_run_id"))return new JSONObject().put("status","Zlecenie bez ID; nie powtarzaj.");
                String run=id(r.optString("workflow_run_id"));
                if(recoverChat)store.saveDispatch(key,pending.put("run_id",run));
                JSONObject row=new JSONObject().put("run_id",run).put("workflow",p.getString("workflow_id")).put("branch",b).put("status","queued");store.saveRun(key,row);return row;
            }catch(Exception e){if(recoverChat)return new JSONObject().put("status","Odzyskuję istniejące wykonanie; nie ponawiam.");throw e;}
        }
        JSONObject r=call("POST","/pulls",new JSONObject().put("title","Local Agent: reviewed change").put("body","Prepared and confirmed in Local Agent. Please review before merging.").put("head",b).put("base",base).put("draft",true));return new JSONObject().put("number",r.optString("number")).put("draft",r.optBoolean("draft"));
    }
    public JSONObject artifacts(String run)throws Exception{
        String rid=id(run);JSONObject response=call("GET","/actions/runs/"+rid+"/artifacts?per_page=25",null);
        JSONArray in=response.optJSONArray("artifacts"),out=new JSONArray();
        if(in!=null)for(int i=0;i<Math.min(25,in.length());i++){JSONObject x=in.getJSONObject(i);out.put(new JSONObject().put("name",x.optString("name")).put("id",x.optString("id")).put("size_bytes",x.optLong("size_in_bytes")).put("expired",x.optBoolean("expired")));}
        JSONObject snapshot=new JSONObject().put("run_url","https://github.com/"+key+"/actions/runs/"+rid).put("artifacts",out);
        if(in!=null&&(in.length()>25||response.optLong("total_count",in.length())>in.length()))snapshot.put("snapshot_limited",true);
        return snapshot;
    }
    ChatMedia.Remote067 mediaFromSnapshot067(String run,JSONObject snapshot,String expectedKind)throws Exception{
        if(snapshot==null||snapshot.optBoolean("snapshot_limited")||!snapshot.optString("run_url").equals("https://github.com/"+key+"/actions/runs/"+id(run)))
            throw new IOException("Nie potwierdziłem tej samej pełnej listy artefaktów wykonania.");
        JSONArray rows=snapshot.optJSONArray("artifacts");String chosen=null,kind=null;int valid=0;
        if(rows!=null)for(int i=0;i<rows.length();i++){
            JSONObject row=rows.optJSONObject(i);if(row==null)continue;
            String k=RemoteResultPolicy.kind(row.optString("name"),row.optBoolean("expired"),row.optLong("size_bytes"),row.optString("id"));
            if(k!=null){valid++;chosen=row.optString("id");kind=k;}
        }
        if(valid!=1||!expectedKind.equals(kind))throw new IOException("Brak pojedynczego potwierdzonego artefaktu.");
        byte[] raw=http.artifactZip(prefix+"/actions/artifacts/"+id(chosen)+"/zip");
        return "photo".equals(kind)?ChatMedia.Remote067.photo(ArtifactPhoto.extract(raw)):ChatMedia.Remote067.model(raw);
    }
    public byte[] previewPhoto(String run)throws Exception{
        JSONArray rows=artifacts(run).getJSONArray("artifacts");String artifactId=null;int n=0;
        for(int i=0;i<rows.length();i++){JSONObject row=rows.getJSONObject(i);String name=row.optString("name");long size=row.optLong("size_bytes");
            if((name.equals("ai-image")||name.equals("realistic-image"))&&!row.optBoolean("expired")&&size>0&&size<=ArtifactPhoto.MAX_ZIP){artifactId=row.optString("id");n++;}}
        if(n!=1||artifactId==null)throw new IOException("Brak pojedynczego małego artefaktu zdjęcia.");
        return ArtifactPhoto.extract(http.artifactZip(prefix+"/actions/artifacts/"+id(artifactId)+"/zip"));
    }
    private byte[] downloadModelArchive067(String run)throws Exception{
        JSONArray rows=artifacts(run).getJSONArray("artifacts");String artifactId=null;int n=0;
        for(int i=0;i<rows.length();i++){JSONObject row=rows.getJSONObject(i);long size=row.optLong("size_bytes");if("blender-model".equals(row.optString("name"))&&!row.optBoolean("expired")&&size>0&&size<=ArtifactPhoto.MAX_ZIP){artifactId=row.optString("id");n++;}}
        if(n!=1||artifactId==null)throw new IOException("Brak pojedynczego małego artefaktu modelu.");
        return http.artifactZip(prefix+"/actions/artifacts/"+id(artifactId)+"/zip");
    }
    public byte[] modelArchive(String run)throws Exception{
        byte[] archive=downloadModelArchive067(run);ArtifactModel.preview(archive);return archive;
    }
    ChatMedia.Remote067 modelResult067(String run)throws Exception{
        return ChatMedia.Remote067.model(downloadModelArchive067(run));
    }
    public JSONArray jobs(String run)throws Exception{
        JSONArray in=call("GET","/actions/runs/"+id(run)+"/jobs?per_page=20",null).optJSONArray("jobs"),out=new JSONArray();if(in!=null)for(int i=0;i<Math.min(20,in.length());i++){JSONObject x=in.getJSONObject(i);out.put(new JSONObject().put("name",x.optString("name")).put("status",x.optString("status")).put("conclusion",x.optString("conclusion")));}return out;
    }
    public JSONObject check(String run)throws Exception{
        JSONObject r=call("GET","/actions/runs/"+id(run),null);if(!run.equals(r.optString("id")))throw new IOException("Inny ID wykonania.");
        JSONObject row=new JSONObject().put("run_id",run).put("workflow",r.optString("workflow_id")).put("branch",r.optString("head_branch")).put("head_sha",r.optString("head_sha")).put("status",r.optString("status")).put("conclusion",r.optString("conclusion"));store.saveRun(key,row);return row;
    }
}
