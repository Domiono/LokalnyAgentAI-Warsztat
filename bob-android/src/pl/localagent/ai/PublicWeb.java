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
        Matcher m=Pattern.compile("(?:teraz )?(?:otworz|przeczytaj|odczytaj|wejdz w) (?:link|strone|pozycje)\\s+([1-8])").matcher(fold(text).replaceFirst("(?<![ .!?])[ .!?]+$",""));
        return m.matches()?Integer.parseInt(m.group(1)):0;
    }
    static String explicitUrl(String text)throws Exception{
        Matcher m=Pattern.compile("https://[^\\s<>\\x22\\x27]+",Pattern.CASE_INSENSITIVE).matcher(text);if(!m.find())return null;
        String u=m.group().replaceFirst("[.,!?)]+$","");if(m.find())throw new IOException("Podaj jeden adres strony.");validate(new URI(u));return u;
    }
    static String intent(String text){
        String t=fold(text),d=domain(text);
        if(selection(text)>0)return "navigate";
        if(t.replaceAll("\\s+"," ").matches("(?:(?:wiec|a|czy|to) )*(?:(?:mozesz|potrafisz|umiesz|jestes w stanie) (?:korzystac z internetu|(?:wyszukiwac|szukac)(?: informacji)? w internecie|(?:przegladac|przeszukiwac) (?:internet|siec)|otwierac publiczne strony)|masz dostep do internetu|jestes polaczony z internetem|korzystasz z internetu)[ ?!.]*"))return "help";
        if(t.matches("^nie\\s+(?:sprawdz|otworz|czytaj|odczytaj|szukaj).*"))return null;
        if(Pattern.compile("^(?:sprawdz|otworz|przeczytaj|odczytaj)\\s+(?:https://|www\\.)").matcher(t).find())return "read";
        if(!domains(text).isEmpty()&&(t.equals(d)||t.equals("https://"+d)||Pattern.compile("\\b(?:stron\\w*|portal\\w*|witryn\\w*)\\b").matcher(t).find()))return "read";
        return null;
    }
    static boolean validHost(String h){return h!=null&&h.length()<=253&&DOMAIN.matcher(h).matches()&&!h.startsWith("https://");}
    private static final Pattern PATH_TEXT=Pattern.compile("[A-Za-z0-9_./~%-]+");
    private static final Pattern BAD_ESCAPED_PATH=Pattern.compile("[\\\\?#\ufffd]|%[a-fA-F0-9]{2}");
    private static final Pattern PRIVATE_OPERATION=Pattern.compile("(?:^|/)(?:admin|login|logout|signout|signin|account|konto|checkout|cart|koszyk|delete|remove|token)(?:/|$)",Pattern.CASE_INSENSITIVE);
    static String validate(URI url)throws Exception{
        String host=url.getHost(),path=url.getRawPath(),authority=url.getRawAuthority();
        if(path==null||path.isEmpty())path="/";
        if(!"https".equals(url.getScheme())||!validHost(host)||url.getUserInfo()!=null
                ||!(host.equalsIgnoreCase(authority)||(host+":443").equalsIgnoreCase(authority))
                ||url.getQuery()!=null||url.getFragment()!=null||path.length()>500
                ||!PATH_TEXT.matcher(path).matches())throw new IOException("Niedozwolony adres.");
        String decoded=path.indexOf('%')<0?path:url.getPath();
        if(decoded.contains("..")||BAD_ESCAPED_PATH.matcher(decoded).find())
            throw new IOException("Niedozwolony adres.");
        for(int i=0;i<decoded.length();) {
            int cp=decoded.codePointAt(i);
            if(Character.isISOControl(cp)||Character.getType(cp)==Character.FORMAT)
                throw new IOException("Niedozwolony adres.");
            i+=Character.charCount(cp);
        }
        if(PRIVATE_OPERATION.matcher(decoded).find())
            throw new IOException("Nie odczytuję stron logowania, kont ani operacji.");
        return path;
    }
    static final class RateLimit extends IOException {RateLimit(String m){super(m);}}
    private static final Map<String,Long> COOLDOWN=new java.util.concurrent.ConcurrentHashMap<>();
    static long retryAfterSeconds(String value,long now){if(value!=null){try{String v=value.trim();if(v.matches("[0-9]{1,12}"))return Math.max(1,Long.parseLong(v));return Math.max(1,java.time.ZonedDateTime.parse(v,java.time.format.DateTimeFormatter.RFC_1123_DATE_TIME).toEpochSecond()-now);}catch(Exception ignored){}}return 900;}
    static String cooldownKey(String host){return host.toLowerCase(Locale.ROOT).replaceFirst("^www\\.","");}
    static void checkCooldown(String host)throws IOException{TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);ResearchStop059.check();long now=System.currentTimeMillis()/1000;String key=cooldownKey(host);Long until=COOLDOWN.get(key);if(until!=null&&until>now)throw new RateLimit("Witryna ograniczyła odczyty. Poczekam do końca przerwy.");if(until!=null)COOLDOWN.remove(key,until);}
    static void rateLimit(String host,String retryAfter)throws RateLimit{long now=System.currentTimeMillis()/1000;COOLDOWN.merge(cooldownKey(host),now+retryAfterSeconds(retryAfter,now),Math::max);throw new RateLimit("Witryna ograniczyła liczbę odczytów (HTTP 429); odkładam kolejne próby.");}
    static final class HttpError extends IOException {
        final int status;
        HttpError(int status) {
            super("Strona zwróciła HTTP "+status+".");
            this.status=status;
        }
    }

    /** Do not copy exception messages, request URLs, or server text to the chat. */
    static String issue(Exception e) {
        if(e instanceof RateLimit)return "limit odczytów";
        if(e instanceof HttpError) {
            int code=((HttpError)e).status;
            if(code>=100&&code<=599)return "HTTP "+code;
        }
        if(e instanceof UnknownHostException)return "brak adresu serwera";
        if(e instanceof SocketTimeoutException)return "przekroczony czas odczytu";
        if(e instanceof SSLException)return "nie udało się potwierdzić połączenia TLS";
        if(e instanceof EOFException)return "niepełna odpowiedź serwera";
        if(e instanceof SocketException)return "brak połączenia z serwerem";
        if(e instanceof PublicHttpHeaders.Invalid)return "niespójne nagłówki HTTP";
        if(e instanceof PageCharset059.Invalid)return "niepotwierdzone kodowanie tekstu";
        if(e instanceof IOException) {
            // Fixed allowlist for the existing local policy and parser errors.
            String message=e.getMessage();
            if("Adres prywatny lub zastrzeżony.".equals(message)||
               "Brak publicznego adresu IPv4.".equals(message))return "brak publicznego adresu IPv4";
            if("Niedozwolone przekierowanie.".equals(message)||"Za dużo przekierowań.".equals(message))
                return "niepotwierdzone przekierowanie";
            if("Nieobsługiwana kompresja.".equals(message))return "nieobsługiwana kompresja";
            if("Strona przekracza limit odczytu.".equals(message))return "przekroczony rozmiar strony";
            if("Nie jest to strona tekstowa.".equals(message))return "nieobsługiwany typ odpowiedzi";
            if("Brak dostępnego tekstu (strona może wymagać JavaScript).".equals(message))
                return "brak dostępnego tekstu";
            return "niepotwierdzona odpowiedź serwera";
        }
        return "nie potwierdziłem treści";
    }

    static boolean publicIP(InetAddress addr){
        if(!(addr instanceof Inet4Address)||addr.isAnyLocalAddress()||addr.isLoopbackAddress()||addr.isLinkLocalAddress()||addr.isSiteLocalAddress()||addr.isMulticastAddress())return false;
        byte[] b=addr.getAddress();int a=b[0]&255,c=b[1]&255,d=b[2]&255;
        return a>0&&a<224&&a!=10&&a!=127&&!(a==100&&c>=64&&c<=127)&&!(a==169&&c==254)&&!(a==172&&c>=16&&c<=31)&&!(a==192&&(c==168||c==0||c==88&&d==99))&&!(a==198&&(c==18||c==19||c==51&&d==100))&&!(a==203&&c==0&&d==113);
    }
    private static InetAddress resolvePublic(String host)throws Exception{TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
        InetAddress selected=null;for(InetAddress a:InetAddress.getAllByName(host)){if(a instanceof Inet4Address){if(!publicIP(a))throw new IOException("Adres prywatny lub zastrzeżony.");if(selected==null)selected=a;}}
        ResearchStop059.check();
        if(selected==null)throw new IOException("Brak publicznego adresu IPv4.");return selected;
    }
    // Existing socket timeouts apply to individual network operations. This
    // also checks the overall budget between reads from the TLS connection.
    static InputStream bounded(InputStream input,long deadline) {
        return new BufferedInputStream(new FilterInputStream(input) {
            private void checkpoint()throws IOException {
                ResearchStop059.check();
                if (System.nanoTime() - deadline >= 0)
                    throw new SocketTimeoutException("Upłynął czas odczytu.");
            }
            @Override public int read(byte[] b,int offset,int size)throws IOException {
                checkpoint();
                int count=super.read(b,offset,size);
                checkpoint();
                return count;
            }
            @Override public int read()throws IOException {
                checkpoint();
                int value=super.read();
                checkpoint();
                return value;
            }
        });
    }

    private static byte[] body(InputStream in,Map<String,String> headers)throws IOException {
        return body(in,headers,CAP);
    }

    static byte[] body(InputStream in,Map<String,String> headers,int cap)throws IOException {
        String encoding=headers.getOrDefault("content-encoding","identity");
        if(!"identity".equalsIgnoreCase(encoding))throw new IOException("Nieobsługiwana kompresja.");
        String transfer=headers.get("transfer-encoding"),length=headers.get("content-length");
        ByteArrayOutputStream data=new ByteArrayOutputStream();
        byte[] buffer=new byte[8192];
        if(transfer!=null) {
            if(length!=null||!"chunked".equalsIgnoreCase(transfer))
                throw new IOException("Niejednoznaczny lub nieobsługiwany transfer HTTP.");
            while(true) {
                String size=PublicHttpHeaders.line(in,80).split(";",2)[0].trim();
                if(!size.matches("[a-fA-F0-9]{1,15}"))throw new IOException("Nieprawidłowy fragment HTTP.");
                long n=Long.parseLong(size,16);
                if(n==0) {
                    // Require a complete final section. Its fields can never
                    // change the already verified response metadata.
                    PublicHttpHeaders.read(in);
                    break;
                }
                if(n>cap-data.size())throw new IOException("Strona przekracza limit odczytu.");
                copy(in,data,buffer,(int)n,cap);
                if(!PublicHttpHeaders.line(in,2).isEmpty())throw new IOException("Nieprawidłowy separator HTTP.");
            }
        } else {
            long remaining=-1;
            if(length!=null) {
                if(!length.matches("[0-9]{1,18}"))throw new IOException("Nieprawidłowa długość.");
                remaining=Long.parseLong(length);
                if(remaining>cap)throw new IOException("Strona przekracza limit odczytu.");
            }
            copy(in,data,buffer,(int)remaining,cap);
        }
        return data.toByteArray();
    }

    private static void copy(InputStream in,ByteArrayOutputStream data,byte[] buffer,
                             int remaining,int cap)throws IOException {
        while(remaining!=0) {
            ResearchStop059.check();
            int count=in.read(buffer,0,remaining<0?buffer.length:Math.min(remaining,buffer.length));
            if(count<0) {
                if(remaining>0)throw new EOFException();
                break;
            }
            if(count>cap-data.size())throw new IOException("Strona przekracza limit odczytu.");
            data.write(buffer,0,count);
            if(remaining>0)remaining-=count;
        }
    }

    static final class Page {
        final String url,text,title;
        final List<String[]> links,sectionContexts066;
        final List<String> excerpts,body,formatEvidence,documentRows;
        final VisibleEvidence.TableCapture tableCapture;
        org.json.JSONObject sourceDates065=new org.json.JSONObject();
        org.json.JSONObject sourceIdentity065=new org.json.JSONObject();
        org.json.JSONObject plainDocument066=null;
        org.json.JSONObject jsonDocument069=null;
        org.json.JSONArray externalRefs068=new org.json.JSONArray(),internalRefs069=new org.json.JSONArray();

        Page(String url, String text, String title, List<String[]> links, List<String> excerpts,
             List<String> body, VisibleEvidence.Extraction visible, VisibleEvidence.TableCapture tables) {
            this.url=url; this.text=text; this.title=title; this.links=links;
            this.excerpts=excerpts; this.body=body; this.formatEvidence=visible.format; this.tableCapture=tables;
            this.documentRows=visible.rows;this.sectionContexts066=visible.sections066;
        }
    }

    private static String mime(String type)throws IOException{
        String mime=type.split(";",2)[0].trim().toLowerCase(Locale.ROOT);
        if(!Arrays.asList("text/html","application/xhtml+xml","text/plain","text/csv","application/csv","text/tab-separated-values","application/json").contains(mime))
            throw new IOException("Nie jest to strona tekstowa.");
        return mime;
    }

    static Page extractDocument(String url,byte[] raw,String contentType)throws IOException{
        if(raw.length>CAP)throw new IOException("Strona przekracza limit odczytu.");
        ResearchStop059.check();
        String kind=mime(contentType);boolean csv=Arrays.asList("text/csv","application/csv","text/tab-separated-values").contains(kind);
        if(csv&&raw.length>80000)throw new IOException("Publiczny CSV przekracza limit odczytu.");
        if("application/json".equals(kind)){
            if(!JsonDocument069.eligible(url)||raw.length>JsonDocument069.CAP)throw new IOException("Niepotwierdzony publiczny dokument JSON");
            try{
                String text=StandardCharsets.UTF_8.newDecoder().decode(java.nio.ByteBuffer.wrap(raw)).toString();
                org.json.JSONObject captured=JsonDocument069.capture(text);
                VisibleEvidence.Extraction visible=new VisibleEvidence.Extraction(Collections.emptyList(),Collections.emptyList(),Collections.emptyList(),Collections.emptyList(),"");
                Page page=new Page(url,"Odczytałem publiczny dokument JSON: "+url,"",Collections.emptyList(),Collections.emptyList(),Collections.emptyList(),visible,new VisibleEvidence.TableCapture(Collections.emptyList(),0,false));
                page.jsonDocument069=captured;return page;
            }catch(Exception e){throw new IOException("Niepotwierdzony publiczny dokument JSON",e);}
        }
        boolean plain="text/plain".equals(kind);
        String text=PageCharset059.decode(raw,contentType);
        if(csv){
            PublicCsv065.Result parsed=PublicCsv065.visible(text,kind.equals("text/tab-separated-values"));
            VisibleEvidence.Extraction visible=new VisibleEvidence.Extraction(Collections.emptyList(),Collections.emptyList(),Collections.emptyList(),Collections.emptyList(),"");
            return new Page(url,"Odczytałem publiczną stronę: "+url+"\n\n"+parsed.summary,"",Collections.emptyList(),Collections.emptyList(),Collections.emptyList(),visible,parsed.table);
        }
        if(!plain)return extractPage(url,text);
        // Code examples in plain text must never become links or tables.
        org.jsoup.nodes.Document document=org.jsoup.nodes.Document.createShell("");
        document.body().appendText(text);
        Page page=extracted(url,document,ResearchStop059::check);page.plainDocument066=SourceDocument066.capture(text);return page;
    }

    static Page extractPage(String url,String raw)throws IOException{
        Runnable checkpoint=ResearchStop059::check;
        return extracted(url,VisibleEvidence.parse(raw,checkpoint),checkpoint);
    }

    private static Page extracted(String url,org.jsoup.nodes.Document document,Runnable checkpoint)throws IOException{
        org.json.JSONObject sourceDates065=SourceDates065.capture(document);
        SourceJsonld069.capture(sourceDates065,document,url,checkpoint);
        org.json.JSONObject sourceIdentity065=SourceIdentity065.capture(document,url);
        VisibleEvidence.TableCapture tableCapture=VisibleEvidence.tablesIn(document,checkpoint);
        VisibleEvidence.Extraction visible=VisibleEvidence.contentIn(document,checkpoint);
        checkpoint.run();
        if(visible.title.isEmpty() && visible.headings.isEmpty()
                && visible.rows.isEmpty() && tableCapture.tables.isEmpty())
            throw new IOException("Brak dostępnego tekstu (strona może wymagać JavaScript).");

        StringBuilder out=new StringBuilder("Odczytałem publiczną stronę: "+url);
        List<String> excerpts=new ArrayList<>();
        if(!visible.title.isEmpty()){
            out.append("\n\nTytuł: ").append(visible.title);
            excerpts.add(visible.title);
        }
        if(!visible.headings.isEmpty()){
            out.append("\n\nNagłówki: ").append(String.join(" • ", visible.headings));
            excerpts.addAll(visible.headings);
        }
        // Keep the first paragraph even on a document without a title.
        List<String> body=new ArrayList<>();
        for(String row:visible.rows){
            if(row.length()>=30 && row.split("\\s+",4).length>=4)body.add(row);
        }
        if(!visible.rows.isEmpty())
            out.append("\n\nFragment treści: ").append(body.isEmpty()?visible.rows.get(0):body.get(0));
        excerpts.addAll(visible.rows);

        List<String[]> links=new ArrayList<>();
        Set<String> seen=new HashSet<>();
        try{
            URI base=new URI(url);
            String origin=base.getHost().replaceFirst("^www\\.","");
            for(String[] anchor:visible.anchors){
                if(links.size()>=8)break;
                try{
                    URI target=base.resolve(anchor[0]);
                    validate(target);
                    if(!target.getHost().replaceFirst("^www\\.","").equals(origin)
                            || target.equals(base) || !seen.add(target.toString()))continue;
                    links.add(new String[]{target.toString(),anchor[1]});
                }catch(Exception invalidLink){ /* Do not discard other visible links. */ }
            }
        }catch(URISyntaxException invalidBase){throw new IOException("Nieprawidłowy adres strony.");}
        if(!links.isEmpty()){
            out.append("\n\nLinki na tej stronie (napisz np. otwórz link 1):");
            for(int i=0;i<links.size();i++)out.append("\n").append(i+1).append(". ")
                .append(links.get(i)[1]).append(" — ").append(links.get(i)[0]);
        }
        Page page=new Page(url,out.toString(),visible.title,links,PageEvidence.snapshot(excerpts),
                        body,visible,tableCapture);
        page.sourceDates065=sourceDates065;page.sourceIdentity065=sourceIdentity065;
        try{page.externalRefs068=PublicReferences068.capture(visible.references068,url);}catch(Exception ignored){}
        try{page.internalRefs069=InternalReferences069.capture(visible.internal069,url);}catch(Exception ignored){}
        return page;
    }
    static String extract(String url,String raw)throws IOException{return extractPage(url,raw).text;}
    static String read(String host)throws Exception{return readPage("https://"+host).text;}
    interface CaptureHtml070 {void accept(String url,byte[] raw,String contentType,Page page)throws Exception;}
    static Page readPage(String address)throws Exception{return readPage(address,null);}
    static Page readPage(String address,CaptureHtml070 capture)throws Exception{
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
                    ResearchStop059.check();
                    tls.getOutputStream().write(("GET "+path+" HTTP/1.1\r\nHost: "+h+"\r\nUser-Agent: LocalAgentAI/0.19 public website reader\r\nAccept: text/html,text/plain,text/csv,text/tab-separated-values"+(JsonDocument069.eligible(url.toString())?",application/json":"")+"\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));tls.getOutputStream().flush();
                    InputStream in=bounded(tls.getInputStream(),deadline);String[] status=PublicHttpHeaders.line(in,200).split(" ",3);if(status.length<2||!status[0].startsWith("HTTP/1."))throw new IOException("Nieprawidłowa odpowiedź HTTP.");
                    int code=Integer.parseInt(status[1]);Map<String,String> headers=PublicHttpHeaders.read(in);
                    if(Arrays.asList(301,302,303,307,308).contains(code)){if(capture!=null)throw new IOException("Public capture requires exact URL.");String loc=headers.get("location");if(loc==null)throw new IOException("Brak adresu przekierowania.");url=url.resolve(loc);continue;}
                    if(code==429)rateLimit(h,headers.get("retry-after"));if(code!=200)throw new HttpError(code);
                    String type=headers.getOrDefault("content-type","");
                    String kind=mime(type); // Reject non-text responses before downloading the body.
                    if(capture!=null&&!"text/html".equals(kind))throw new IOException("Public capture requires HTML.");
                    if("application/json".equals(kind)&&!JsonDocument069.eligible(url.toString()))throw new IOException("Niepotwierdzony publiczny dokument JSON");
                    byte[] bytes="application/json".equals(kind)?body(in,headers,JsonDocument069.CAP):Arrays.asList("text/csv","application/csv","text/tab-separated-values").contains(kind)?body(in,headers,80000):body(in,headers);
                    Page page=extractDocument(url.toString(),bytes,type);
                    if(capture!=null){ResearchStop059.check();capture.accept(url.toString(),bytes,type,page);}
                    return page;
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
                    ResearchStop059.check();
                    tls.getOutputStream().write(("GET "+path+" HTTP/1.1\r\nHost: "+h+"\r\nUser-Agent: BobAI/0.58 public feed reader\r\nAccept: application/rss+xml,application/atom+xml,application/xml,text/xml\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));tls.getOutputStream().flush();
                    InputStream in=bounded(tls.getInputStream(),deadline);String[] status=PublicHttpHeaders.line(in,200).split(" ",3);if(status.length<2||!status[0].startsWith("HTTP/1."))throw new IOException("HTTP");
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
                    ResearchStop059.check();
                    tls.getOutputStream().write(("GET "+path+" HTTP/1.1\r\nHost: "+h+"\r\nUser-Agent: BobAI/official-docs-index\r\nAccept: application/octet-stream,*/*\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));tls.getOutputStream().flush();
                    InputStream in=bounded(tls.getInputStream(),deadline);String[] status=PublicHttpHeaders.line(in,200).split(" ",3);if(status.length<2||!status[0].startsWith("HTTP/1."))throw new IOException("Nieprawidłowa odpowiedź HTTP.");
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
