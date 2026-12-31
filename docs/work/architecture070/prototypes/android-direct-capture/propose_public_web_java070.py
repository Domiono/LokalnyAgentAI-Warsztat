"""Pure proposed text transform only; never writes the production tree."""
def propose(source):
    old='    static Page readPage(String address)throws Exception{'
    marker='    static final class Feed '
    assert source.count(old)==1 and source.count(marker)==1
    i,j=source.index(old),source.index(marker)
    part=source[i:j]
    part=part.replace(old,'    interface CaptureHtml070 {void accept(String url,byte[] raw,String contentType,Page page)throws Exception;}\n    static Page readPage(String address)throws Exception{return readPage(address,null);}\n    static Page readPage(String address,CaptureHtml070 capture)throws Exception{',1)
    redirect='if(Arrays.asList(301,302,303,307,308).contains(code)){String loc=headers.get("location");'
    assert part.count(redirect)==1
    part=part.replace(redirect,'if(Arrays.asList(301,302,303,307,308).contains(code)){if(capture!=null)throw new IOException("Public capture requires exact URL.");String loc=headers.get("location");')
    mime='String kind=mime(type); // Reject non-text responses before downloading the body.'
    assert part.count(mime)==1
    part=part.replace(mime,mime+'\n                    if(capture!=null&&!"text/html".equals(kind))throw new IOException("Public capture requires HTML.");')
    ret='return extractDocument(url.toString(),"application/json".equals(kind)?body(in,headers,JsonDocument069.CAP):Arrays.asList("text/csv","application/csv","text/tab-separated-values").contains(kind)?body(in,headers,80000):body(in,headers),type);'
    assert part.count(ret)==1
    part=part.replace(ret,'byte[] bytes="application/json".equals(kind)?body(in,headers,JsonDocument069.CAP):Arrays.asList("text/csv","application/csv","text/tab-separated-values").contains(kind)?body(in,headers,80000):body(in,headers);\n                    Page page=extractDocument(url.toString(),bytes,type);\n                    if(capture!=null){ResearchStop059.check();capture.accept(url.toString(),bytes,type,page);}\n                    return page;')
    return source[:i]+part+source[j:]
