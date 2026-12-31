package pl.localagent.ai;
import java.io.IOException;
import org.json.JSONObject;

/** Exact known generator lookup, not the first page of workflow browse. */
final class WorkshopGenerator066{
    static final class Unavailable extends IOException{Unavailable(String text){super(text);}}
    static String filename(String path)throws IOException{
        if(".github/workflows/creative.yml".equals(path))return "creative.yml";
        if(".github/workflows/photo.yml".equals(path))return "photo.yml";
        if(".github/workflows/photo-real.yml".equals(path))return "photo-real.yml";
        throw new IOException("Nieznany generator warsztatu.");
    }
    static String workflow(String tool)throws IOException{
        switch(tool){case "image":return ".github/workflows/photo.yml";case "image_real":return ".github/workflows/photo-real.yml";case "model3d":return ".github/workflows/creative.yml";default:throw new IOException("Nieznany generator warsztatu.");}
    }
    static String recipe(String tool)throws IOException{workflow(tool);return "model3d".equals(tool)?"creative/recipe.json":"creative/photo.json";}
    static String status(Exception e){
        int code=e instanceof GitHubControl.HttpFailure?((GitHubControl.HttpFailure)e).status:-1;
        switch(code){
            case 404:return "GitHub zwrócił HTTP 404 (plik nie istnieje albo dostęp go nie obejmuje)";
            case 401:return "GitHub nie potwierdził uwierzytelnienia (HTTP 401)";
            case 403:case 429:return "GitHub ograniczył odczyt (HTTP "+code+": uprawnienia lub limit)";
            default:return code>0?"GitHub zwrócił HTTP "+code:"Nie potwierdzono odpowiedzi GitHub";
        }
    }
    static Unavailable failure(String repo,String path,String reason){return new Unavailable("Warsztat "+repo+": "+path+". "+reason+". Nie uruchomiłem generatora.");}
    static String request(String text){
        String t=NaturalChat.fold(text).trim().replaceFirst("[ .!?]+$","");
        if(t.equals("sprawdz generator 3d")||t.equals("sprawdz generator 3d w githubie")||t.equals("sprawdz generator modeli 3d"))return "model3d";
        if(t.equals("sprawdz generator zdjec")||t.equals("sprawdz generator zdjec w githubie")||t.equals("sprawdz generator realistycznych obrazow"))return "image_real";
        if(t.equals("sprawdz szybki generator zdjec")||t.equals("sprawdz sd-turbo w githubie"))return "image";
        return null;
    }
    static String check(GitHubControl gh,String tool)throws Exception{
        if(gh==null)return "Nie połączono warsztatu GitHub. Nie uruchomiłem generatora.";
        String repo=gh.info().getString("repo"),wf=workflow(tool),path=recipe(tool);
        try{gh.namedWorkflow066(wf);}catch(Unavailable e){return e.getMessage();}
        try{gh.read(path);}catch(Exception e){return failure(repo,path,status(e)+"; recepta jest niepotwierdzona").getMessage();}
        return "Warsztat "+repo+": "+wf+" jest aktywny; odczyt "+path+" potwierdzony. Nie sprawdzałem prawa zapisu, wykonania ani kosztów. Nie uruchomiłem generatora.";
    }
}
