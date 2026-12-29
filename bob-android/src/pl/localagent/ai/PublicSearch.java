package pl.localagent.ai;
import java.net.*;
import javax.net.ssl.HttpsURLConnection;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.json.*;
/** One explicit free keyless search (official endpoint), no auth or paid fallback. */
final class PublicSearch {
    static final int CAP=512*1024;
    private static String clean(String s,int n){String r=s.replaceAll("\\s+"," ").trim();return r.substring(0,Math.min(n,r.length()));}
    static JSONObject parseResult(String data,String query)throws Exception{
        JSONObject root=new JSONObject(data);JSONArray rows=root.optJSONArray("results"),links=new JSONArray();Set<String> seen=new HashSet<>();
        if(rows==null)throw new IOException("Nie otrzymałem wyników wyszukiwania.");
        for(int i=0;i<Math.min(12,rows.length())&&links.length()<5;i++){
            JSONObject row=rows.optJSONObject(i);if(row==null)continue;String url=row.optString("url"),title=clean(row.optString("title"),160);
            try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}
            if(title.isEmpty()||!seen.add(url))continue;
            links.put(new JSONObject().put("url",url).put("label",title).put("snippet",clean(row.optString("content"),180)));
        }
        if(links.length()==0)throw new IOException("Brak wyników z publicznymi adresami, które mogę bezpiecznie otworzyć.");
        return new JSONObject().put("query",query).put("links",links).put("provider","Tavily (darmowy tryb bez klucza)");
    }
    static JSONObject search(String query)throws Exception{
        String q=PublicSearchPolicy.check(query);
        byte[] body=new JSONObject().put("query",q).put("search_depth","basic").put("max_results",5).put("include_answer",false).put("include_raw_content",false).toString().getBytes(StandardCharsets.UTF_8);
        HttpsURLConnection c=(HttpsURLConnection)new URL("https://api.tavily.com/search").openConnection(Proxy.NO_PROXY);
        c.setRequestMethod("POST");c.setDoOutput(true);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);
        c.setRequestProperty("Content-Type","application/json");c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","identity");
        c.setRequestProperty("X-Tavily-Access-Mode","keyless");c.setRequestProperty("User-Agent","LocalAgentAI/0.22 public search");c.setFixedLengthStreamingMode(body.length);
        try{
            try(OutputStream out=c.getOutputStream()){out.write(body);}
            int code=c.getResponseCode();
            if(code==401||code==403||code==429)throw new IOException("Darmowy dostęp do wyszukiwarki jest chwilowo niedostępny lub wyczerpany. Nie korzystam z płatnych opcji.");
            if(code!=200)throw new IOException("Wyszukiwarka zwróciła HTTP "+code+".");
            String enc=c.getHeaderField("Content-Encoding"),type=c.getContentType();
            if((enc!=null&&!enc.equalsIgnoreCase("identity"))||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json"))throw new IOException("Nieobsługiwana odpowiedź wyszukiwarki.");
            ByteArrayOutputStream o=new ByteArrayOutputStream();byte[] b=new byte[8192];try(InputStream in=c.getInputStream()){int n;while((n=in.read(b))!=-1){if(o.size()+n>CAP)throw new IOException("Odpowiedź przekracza limit.");o.write(b,0,n);}}
            return parseResult(new String(o.toByteArray(),StandardCharsets.UTF_8),q);
        }finally{c.disconnect();}
    }
    static JSONObject specialized(String scope,String query)throws Exception{
        String q=PublicSearchPolicy.check(query),encoded=URLEncoder.encode(q,"UTF-8"),address,provider;
        if("wiki".equals(scope)){address="https://pl.wikipedia.org/w/rest.php/v1/search/page?q="+encoded+"&limit=5";provider="Wyniki tylko z polskiej Wikipedii";}
        else if("github".equals(scope)){address="https://api.github.com/search/repositories?q="+encoded+"&per_page=5";provider="Wyłącznie publiczne repozytoria GitHub (nie wyszukiwanie kodu)";}
        else throw new IOException("Nieobsługiwane źródło.");
        HttpsURLConnection c=(HttpsURLConnection)new URL(address).openConnection(Proxy.NO_PROXY);
        c.setRequestMethod("GET");c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","LocalAgentAI/0.22 public source search");
        JSONObject d;
        try{
            int code=c.getResponseCode();if(code!=200)throw new IOException("Publiczne źródło zwróciło HTTP "+code+".");
            String enc=c.getHeaderField("Content-Encoding"),type=c.getContentType();if((enc!=null&&!enc.equalsIgnoreCase("identity"))||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json"))throw new IOException("Nieobsługiwana odpowiedź źródła.");
            ByteArrayOutputStream o=new ByteArrayOutputStream();byte[] b=new byte[8192];try(InputStream in=c.getInputStream()){int n;while((n=in.read(b))!=-1){if(o.size()+n>CAP)throw new IOException("Odpowiedź przekracza limit.");o.write(b,0,n);}}d=new JSONObject(new String(o.toByteArray(),StandardCharsets.UTF_8));
        }finally{c.disconnect();}
        JSONArray rows=d.optJSONArray("wiki".equals(scope)?"pages":"items"),links=new JSONArray();if(rows==null)throw new IOException("Brak wyników.");
        for(int i=0;i<Math.min(5,rows.length());i++){JSONObject row=rows.optJSONObject(i);if(row==null)continue;String url,label,snippet;
            if("wiki".equals(scope)){String key=row.optString("key");if(key.isEmpty()||key.contains(":"))continue;url="https://pl.wikipedia.org/wiki/"+URLEncoder.encode(key,"UTF-8").replace("+","%20");label=row.optString("title");snippet=row.optString("excerpt").replaceAll("<[^>]*>","");}
            else{if(!row.has("private")||row.optBoolean("private",true))continue;url=row.optString("html_url");label=row.optString("full_name");snippet=row.optString("description");}
            try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}
            if(!label.isEmpty())links.put(new JSONObject().put("url",url).put("label",clean(label,160)).put("snippet",clean(snippet,180)));
        }
        if(links.length()==0)throw new IOException("Brak publicznych wyników w tym źródle.");
        return new JSONObject().put("query",q).put("links",links).put("provider",provider);
    }
    static String format(JSONObject r)throws Exception{
        StringBuilder s=new StringBuilder("Wyniki publicznego wyszukiwania: "+r.getString("query")+"\n\nŹródło wyników: "+r.getString("provider"));JSONArray links=r.getJSONArray("links");
        for(int i=0;i<links.length();i++){JSONObject row=links.getJSONObject(i);s.append("\n\n").append(i+1).append(". ").append(row.getString("label")).append("\n").append(row.getString("url"));String snippet=row.optString("snippet");if(!snippet.isEmpty())s.append("\nFragment wyniku: ").append(snippet);}
        return s.append("\n\nNapisz np. „otwórz link 1”, żebym sprawdził stronę źródłową.").toString();
    }
}
