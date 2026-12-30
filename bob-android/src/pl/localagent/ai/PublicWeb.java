package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.*;
/** Public HTTPS homepage reader: no cookies, JS, auth, proxy, private address or cross-site redirect. */
final class PublicWeb {
    private static final int CAP=2*1024*1024;
    private static final Pattern DOMAIN=Pattern.compile("(?<![\\w@./-])(?:https://)?(?:www\\.)?(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\\.)+(?:pl|com|org|net|eu|edu|gov|io|dev|info|de|uk|fr|co|app|me|ai|tech)(?![\\w.-])",Pattern.CASE_INSENSITIVE);
    private static String fold(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
    static Set<String> domains(String text){
        Set<String> domains=new HashSet<>();Matcher m=DOMAIN.matcher(text);
        while(m.find())domains.add(m.group().toLowerCase(Locale.ROOT).replaceFirst("^https://",""));
        return domains;
    }
    static String domain(String text){Set<String> values=domains(text);return values.size()==1?values.iterator().next():null;}
    static int selection(String text){
        Matcher m=Pattern.compile("(?:teraz )?(?:otworz|przeczytaj|odczytaj|wejdz w) (?:link|strone|pozycje)\\s+([1-8])").matcher(fold(text).replaceFirst("[ .!?]+$",""));
        return m.matches()?Integer.parseInt(m.group(1)):0;
    }
    static String explicitUrl(String text)throws Exception{
        Matcher m=Pattern.compile("https://[^\\s<>\\x22\\x27]+",Pattern.CASE_INSENSITIVE).matcher(text);if(!m.find())return null;
        String u=m.group().replaceFirst("[.,!?)]+$","");if(m.find())throw new IOException("Podaj jeden adres strony.");validate(new URI(u));return u;
    }
    static String intent(String text){
        String t=fold(text),d=domain(text);
        if(selection(text)>0)return "navigate";
        if(t.matches("(?:(?:wiec|a|czy|to) )*(?:(?:mozesz|potrafisz|umiesz) (?:korzystac z internetu|wyszukiwac w internecie|przegladac internet)|masz dostep do internetu|jestes polaczony z internetem|korzystasz z internetu)[ ?!.]*"))return "help";
        if(t.matches("^nie\\s+(?:sprawdz|otworz|czytaj|odczytaj|szukaj).*"))return null;
        if(Pattern.compile("^(?:sprawdz|otworz|przeczytaj|odczytaj)\\s+(?:https://|www\\.)").matcher(t).find())return "read";
        if(!domains(text).isEmpty()&&(t.equals(d)||t.equals("https://"+d)||Pattern.compile("\\b(?:stron\\w*|portal\\w*|witryn\\w*)\\b").matcher(t).find()))return "read";
        return null;
    }
    static boolean validHost(String h){return h!=null&&h.length()<=253&&DOMAIN.matcher(h).matches()&&!h.startsWith("https://");}
    static String validate(URI url)throws Exception{
        String h=url.getHost(),p=url.getRawPath();if(p==null||p.isEmpty())p="/";
        String decoded=url.getPath();if(decoded==null)decoded="/";
        if(!"https".equals(url.getScheme())||!validHost(h)||url.getUserInfo()!=null||(url.getPort()!=-1&&url.getPort()!=443)||url.getQuery()!=null||url.getFragment()!=null||p.length()>500||!p.matches("[A-Za-z0-9_./~%-]+")||decoded.contains("..")||decoded.contains("\\"))throw new IOException("Niedozwolony adres.");
        if(Pattern.compile("(?:^|/)(?:admin|login|logout|signout|signin|account|konto|checkout|cart|koszyk|delete|remove|token)(?:/|$)",Pattern.CASE_INSENSITIVE).matcher(decoded).find())throw new IOException("Nie odczytuję stron logowania, kont ani operacji.");
        return p;
    }
    static final class RateLimit extends IOException {RateLimit(String m){super(m);}}
    private static final Map<String,Long> COOLDOWN=new java.util.concurrent.ConcurrentHashMap<>();
    static long retryAfterSeconds(String value,long now){if(value!=null){try{String v=value.trim();if(v.matches("[0-9]{1,12}"))return Math.max(1,Long.parseLong(v));return Math.max(1,java.time.ZonedDateTime.parse(v,java.time.format.DateTimeFormatter.RFC_1123_DATE_TIME).toEpochSecond()-now);}catch(Exception ignored){}}return 900;}
    static String cooldownKey(String host){return host.toLowerCase(Locale.ROOT).replaceFirst("^www\\.","");}
    static void checkCooldown(String host)throws RateLimit{long now=System.currentTimeMillis()/1000;String key=cooldownKey(host);Long until=COOLDOWN.get(key);if(until!=null&&until>now)throw new RateLimit("Witryna ograniczyła odczyty. Poczekam do końca przerwy.");if(until!=null)COOLDOWN.remove(key,until);}
    static void rateLimit(String host,String retryAfter)throws RateLimit{long now=System.currentTimeMillis()/1000;COOLDOWN.merge(cooldownKey(host),now+retryAfterSeconds(retryAfter,now),Math::max);throw new RateLimit("Witryna ograniczyła liczbę odczytów (HTTP 429); odkładam kolejne próby.");}
    static boolean publicIP(InetAddress addr){
        if(!(addr instanceof Inet4Address)||addr.isAnyLocalAddress()||addr.isLoopbackAddress()||addr.isLinkLocalAddress()||addr.isSiteLocalAddress()||addr.isMulticastAddress())return false;
        byte[] b=addr.getAddress();int a=b[0]&255,c=b[1]&255,d=b[2]&255;
        return a>0&&a<224&&a!=10&&a!=127&&!(a==100&&c>=64&&c<=127)&&!(a==169&&c==254)&&!(a==172&&c>=16&&c<=31)&&!(a==192&&(c==168||c==0||c==88&&d==99))&&!(a==198&&(c==18||c==19||c==51&&d==100))&&!(a==203&&c==0&&d==113);
    }
    private static InetAddress resolvePublic(String host)throws Exception{
        InetAddress selected=null;for(InetAddress a:InetAddress.getAllByName(host)){if(a instanceof Inet4Address){if(!publicIP(a))throw new IOException("Adres prywatny lub zastrzeżony.");if(selected==null)selected=a;}}
        if(selected==null)throw new IOException("Brak publicznego adresu IPv4.");return selected;
    }
    private static String line(InputStream in,int max)throws IOException{
        ByteArrayOutputStream o=new ByteArrayOutputStream();int c;
        while((c=in.read())!=-1&&c!='\n'){if(o.size()>=max)throw new IOException("Za długi nagłówek.");if(c!='\r')o.write(c);}
        if(c==-1&&o.size()==0)throw new EOFException();return o.toString("ISO-8859-1");
    }
    private static byte[] body(InputStream in,Map<String,String> headers)throws IOException{return body(in,headers,CAP);}
    private static byte[] body(InputStream in,Map<String,String> headers,int cap)throws IOException{
        ByteArrayOutputStream o=new ByteArrayOutputStream();String enc=headers.getOrDefault("content-encoding","identity"),transfer=headers.getOrDefault("transfer-encoding","");
        if(!enc.equalsIgnoreCase("identity"))throw new IOException("Nieobsługiwana kompresja.");
        byte[] buf=new byte[8192];
        if(transfer.equalsIgnoreCase("chunked")){
            while(true){String l=line(in,80).split(";",2)[0].trim();int n;try{n=Integer.parseInt(l,16);}catch(Exception e){throw new IOException("Nieprawidłowy fragment HTTP.");}if(n==0)break;if(n<0||o.size()+((long)n)>cap)throw new IOException("Strona przekracza limit odczytu.");int remaining=n;while(remaining>0){int k=in.read(buf,0,Math.min(remaining,buf.length));if(k<0)throw new EOFException();o.write(buf,0,k);remaining-=k;}if(!line(in,2).isEmpty())throw new IOException("Nieprawidłowy separator HTTP.");}
        }else if(transfer.isEmpty()){
            int remaining=-1;if(headers.containsKey("content-length")){try{remaining=Integer.parseInt(headers.get("content-length"));}catch(Exception e){throw new IOException("Nieprawidłowa długość.");}if(remaining<0||remaining>cap)throw new IOException("Strona przekracza limit odczytu.");}
            while(remaining!=0){int k=in.read(buf,0,remaining<0?buf.length:Math.min(remaining,buf.length));if(k<0){if(remaining>0)throw new EOFException();break;}if(o.size()+k>cap)throw new IOException("Strona przekracza limit odczytu.");o.write(buf,0,k);if(remaining>0)remaining-=k;}
        }else throw new IOException("Nieobsługiwany transfer HTTP.");
        return o.toByteArray();
    }
    private static String strip(String s,int n){
        String r=s.replaceAll("(?s)<[^>]{0,2000}>"," ").replace("&amp;","&").replace("&nbsp;"," ").replace("&quot;","\"").replace("&#39;","'").replace("&lt;","<").replace("&gt;",">").replaceAll("\\s+"," ").trim();
        return r.substring(0,Math.min(n,r.length()));
    }
    static final class Page {
        final String url,text;final List<String[]> links;final List<String> excerpts,body,formatEvidence;final VisibleEvidence.TableCapture tableCapture;
        Page(String u,String t,List<String[]> l,List<String> e,List<String> b){this(u,t,l,e,b,Collections.emptyList());}
        Page(String u,String t,List<String[]> l,List<String> e,List<String> b,List<String> f){this(u,t,l,e,b,f,null);}
        Page(String u,String t,List<String[]> l,List<String> e,List<String> b,List<String> f,VisibleEvidence.TableCapture capture){url=u;text=t;links=l;excerpts=e;body=b;formatEvidence=f;tableCapture=capture;}
    }
    static Page extractPage(String url,String raw)throws IOException{
        VisibleEvidence.TableCapture tableCapture=null;try{tableCapture=VisibleEvidence.captureTables(raw);}catch(Exception ignored){}
        String h=raw.replaceAll("(?is)<!--.*?-->|<(script|style|noscript|template|svg|iframe)\\b[^>]*>.*?</\\1\\s*>"," ");
        StringBuilder out=new StringBuilder("Odczytałem publiczną stronę: "+url);boolean evidence=false;List<String> excerpts=new ArrayList<>();
        Matcher t=Pattern.compile("(?is)<title\\b[^>]*>(.*?)</title\\s*>").matcher(h);if(t.find()){String s=strip(t.group(1),180);if(!s.isEmpty()){out.append("\n\nTytuł: ").append(s);excerpts.add(s);evidence=true;}}
        Matcher heads=Pattern.compile("(?is)<h[123]\\b[^>]*>(.*?)</h[123]\\s*>").matcher(h);int n=0;
        while(heads.find()&&n<5){String s=strip(heads.group(1),200);if(s.length()<3)continue;out.append(n==0?"\n\nNagłówki: ":" • ").append(s);excerpts.add(s);n++;evidence=true;}
        Matcher para=Pattern.compile("(?is)<p\\b[^>]*>(.*?)</p\\s*>").matcher(h);
        int pn=0;while(para.find()&&pn<8){String s=strip(para.group(1),350);if(s.length()>=30){if(pn==0)out.append("\n\nFragment treści: ").append(s);excerpts.add(s);evidence=true;pn++;}}
        VisibleEvidence.Extraction detailed=VisibleEvidence.detailed(raw);List<String> expanded=detailed.rows;if(!evidence&&!expanded.isEmpty()){out.append("\n\nFragment treści: ").append(expanded.get(0));evidence=true;}if(!evidence&&(tableCapture==null||tableCapture.tables.isEmpty()))throw new IOException("Brak dostępnego tekstu (strona może wymagać JavaScript).");
        List<String[]> links=new ArrayList<>();Set<String> seen=new HashSet<>();
        try{
            URI base=new URI(url);String origin=base.getHost().replaceFirst("^www\\.","");
            Matcher a=Pattern.compile("(?is)<a\\b[^>]*?\\bhref\\s*=\\s*([\\x22\\x27])(.*?)\\1[^>]*>(.*?)</a\\s*>").matcher(h);
            while(a.find()&&links.size()<8){try{
                String href=a.group(2).replace("&amp;","&"),label=strip(a.group(3),100);if(href.startsWith("#")||label.isEmpty())continue;
                URI target=base.resolve(href);validate(target);
                if(!target.getHost().replaceFirst("^www\\.","").equals(origin)||target.equals(base)||!seen.add(target.toString()))continue;
                links.add(new String[]{target.toString(),label});
            }catch(Exception ignored){}}
        }catch(Exception ignored){}
        if(!links.isEmpty()){out.append("\n\nLinki na tej stronie (napisz np. otwórz link 1):");for(int i=0;i<links.size();i++)out.append("\n").append(i+1).append(". ").append(links.get(i)[1]).append(" — ").append(links.get(i)[0]);}
        List<String> mainBody=new ArrayList<>();String title=excerpts.isEmpty()?"":excerpts.get(0);for(String row:expanded)if(!row.equals(title)&&row.length()>=30&&row.split("\\s+").length>=4)mainBody.add(row);
        if(!expanded.isEmpty()){if(excerpts.size()>0)expanded.add(0,excerpts.get(0));return new Page(url,out.toString(),links,PageEvidence.snapshot(expanded),new ArrayList<>(mainBody.subList(0,Math.min(300,mainBody.size()))),detailed.format,tableCapture);}return new Page(url,out.toString(),links,PageEvidence.snapshot(excerpts),new ArrayList<>(mainBody.subList(0,Math.min(300,mainBody.size()))),detailed.format,tableCapture);
    }
    static String extract(String url,String raw)throws IOException{return extractPage(url,raw).text;}
    static String read(String host)throws Exception{return readPage("https://"+host).text;}
    static Page readPage(String address)throws Exception{
        URI url=new URI(address);validate(url);String origin=url.getHost().replaceFirst("^www\\.","");long deadline=System.nanoTime()+25_000_000_000L;
        for(int i=0;i<4;i++){
            String h=url.getHost(),path=validate(url);
            if(!h.replaceFirst("^www\\.","").equals(origin))throw new IOException("Niedozwolone przekierowanie.");
            if(System.nanoTime()>deadline)throw new SocketTimeoutException("Upłynął czas odczytu.");
            checkCooldown(h);InetAddress ip=resolvePublic(h);
            try(Socket raw=new Socket(Proxy.NO_PROXY)){
                raw.connect(new InetSocketAddress(ip,443),10000);raw.setSoTimeout(10000);
                SSLSocketFactory factory=(SSLSocketFactory)SSLSocketFactory.getDefault();
                try(SSLSocket tls=(SSLSocket)factory.createSocket(raw,h,443,true)){
                    SSLParameters params=tls.getSSLParameters();params.setEndpointIdentificationAlgorithm("HTTPS");params.setServerNames(Collections.singletonList(new SNIHostName(h)));tls.setSSLParameters(params);tls.startHandshake();
                    tls.getOutputStream().write(("GET "+path+" HTTP/1.1\r\nHost: "+h+"\r\nUser-Agent: LocalAgentAI/0.19 public website reader\r\nAccept: text/html,text/plain\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));tls.getOutputStream().flush();
                    InputStream in=new BufferedInputStream(tls.getInputStream());String[] status=line(in,200).split(" ",3);if(status.length<2||!status[0].startsWith("HTTP/1."))throw new IOException("Nieprawidłowa odpowiedź HTTP.");
                    int code=Integer.parseInt(status[1]);Map<String,String> headers=PublicHttpHeaders.read(in);
                    if(Arrays.asList(301,302,303,307,308).contains(code)){String loc=headers.get("location");if(loc==null)throw new IOException("Brak adresu przekierowania.");url=url.resolve(loc);continue;}
                    if(code==429)rateLimit(h,headers.get("retry-after"));if(code!=200)throw new IOException("Strona zwróciła HTTP "+code+".");
                    String type=headers.getOrDefault("content-type","").split(";")[0].trim().toLowerCase(Locale.ROOT);if(!Arrays.asList("text/html","application/xhtml+xml","text/plain").contains(type))throw new IOException("Nie jest to strona tekstowa.");
                    return extractPage(url.toString(),new String(body(in,headers),StandardCharsets.UTF_8));
                }
            }
        }
        throw new IOException("Za dużo przekierowań.");
    }
    static final class Feed {final String url;final byte[] data;Feed(String u,byte[] d){url=u;data=d;}}
    static Feed readFeed(String address)throws Exception{
        URI url=new URI(address);validate(url);String origin=url.getHost().replaceFirst("^www\\.","");long deadline=System.nanoTime()+25_000_000_000L;
        for(int i=0;i<3;i++){
            String h=url.getHost(),path=validate(url);
            if(!h.replaceFirst("^www\\.","").equals(origin)||System.nanoTime()>deadline)throw new IOException("Niedozwolone przekierowanie lub czas.");
            checkCooldown(h);InetAddress ip=resolvePublic(h);
            try(Socket raw=new Socket(Proxy.NO_PROXY)){
                raw.connect(new InetSocketAddress(ip,443),10000);raw.setSoTimeout(10000);
                SSLSocketFactory factory=(SSLSocketFactory)SSLSocketFactory.getDefault();
                try(SSLSocket tls=(SSLSocket)factory.createSocket(raw,h,443,true)){
                    SSLParameters params=tls.getSSLParameters();params.setEndpointIdentificationAlgorithm("HTTPS");params.setServerNames(Collections.singletonList(new SNIHostName(h)));tls.setSSLParameters(params);tls.startHandshake();
                    tls.getOutputStream().write(("GET "+path+" HTTP/1.1\r\nHost: "+h+"\r\nUser-Agent: BobAI/0.58 public feed reader\r\nAccept: application/rss+xml,application/atom+xml,application/xml,text/xml\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));tls.getOutputStream().flush();
                    InputStream in=new BufferedInputStream(tls.getInputStream());String[] status=line(in,200).split(" ",3);if(status.length<2||!status[0].startsWith("HTTP/1."))throw new IOException("HTTP");
                    int code=Integer.parseInt(status[1]);Map<String,String> headers=PublicHttpHeaders.read(in);
                    if(Arrays.asList(301,302,303,307,308).contains(code)){String loc=headers.get("location");if(loc==null)throw new IOException("Brak przekierowania.");url=url.resolve(loc);continue;}
                    if(code==429)rateLimit(h,headers.get("retry-after"));if(code!=200)throw new IOException("Kanał HTTP "+code);
                    String type=headers.getOrDefault("content-type","").split(";")[0].trim().toLowerCase(Locale.ROOT);
                    if(!Arrays.asList("application/rss+xml","application/atom+xml","application/xml","text/xml").contains(type))throw new IOException("Nie jest to kanał XML.");
                    return new Feed(url.toString(),body(in,headers,PublicFeed058.CAP));
                }
            }
        }
        throw new IOException("Za dużo przekierowań.");
    }
    static final class Inventory {final String root;final byte[] data;final long cacheSeconds;Inventory(String r,byte[] d){this(r,d,0);}Inventory(String r,byte[] d,long seconds){root=r;data=d;cacheSeconds=seconds;}}
    static Inventory readInventory(String root)throws Exception{
        URI url=new URI(root+"objects.inv");validate(url);String origin=url.getHost();checkCooldown(origin);
        byte[] cached=InventoryCache.get(root,System.nanoTime());if(cached!=null)return new Inventory(root,cached);
        long deadline=System.nanoTime()+25_000_000_000L;
        for(int i=0;i<3;i++){
            String h=url.getHost(),path=validate(url);
            if(!h.equals(origin)||!path.endsWith("/objects.inv")||System.nanoTime()>deadline)throw new IOException("Nieprawidłowy indeks dokumentacji.");
            checkCooldown(h);InetAddress ip=resolvePublic(h);
            try(Socket raw=new Socket(Proxy.NO_PROXY)){
                raw.connect(new InetSocketAddress(ip,443),10000);raw.setSoTimeout(10000);
                SSLSocketFactory factory=(SSLSocketFactory)SSLSocketFactory.getDefault();
                try(SSLSocket tls=(SSLSocket)factory.createSocket(raw,h,443,true)){
                    SSLParameters params=tls.getSSLParameters();params.setEndpointIdentificationAlgorithm("HTTPS");params.setServerNames(Collections.singletonList(new SNIHostName(h)));tls.setSSLParameters(params);tls.startHandshake();
                    tls.getOutputStream().write(("GET "+path+" HTTP/1.1\r\nHost: "+h+"\r\nUser-Agent: BobAI/official-docs-index\r\nAccept: application/octet-stream,*/*\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));tls.getOutputStream().flush();
                    InputStream in=new BufferedInputStream(tls.getInputStream());String[] status=line(in,200).split(" ",3);if(status.length<2||!status[0].startsWith("HTTP/1."))throw new IOException("Nieprawidłowa odpowiedź HTTP.");
                    int code=Integer.parseInt(status[1]);Map<String,String> headers=PublicHttpHeaders.read(in);
                    if(Arrays.asList(301,302,303,307,308).contains(code)){String loc=headers.get("location");if(loc==null)throw new IOException("Brak przekierowania.");url=url.resolve(loc);continue;}
                    if(code==429)rateLimit(h,headers.get("retry-after"));if(code!=200)throw new IOException("Indeks zwrócił HTTP "+code);
                    String finalRoot=url.toString().substring(0,url.toString().lastIndexOf('/')+1);byte[] data=body(in,headers);
                    long ttl=InventoryCache.ttl(headers,System.currentTimeMillis()/1000);
                    return new Inventory(finalRoot,data,finalRoot.equals(root)?ttl:0);
                }
            }
        }
        throw new IOException("Za dużo przekierowań.");
    }

}
