package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import java.security.*;
import javax.xml.parsers.*;
import org.w3c.dom.*;
import org.xml.sax.InputSource;
import org.json.*;

/** Same deliberately bounded OPC profile; bytes from independently approved local selection only. */
public final class LocalDocx076 {
 static final int MAX=4*1024*1024;
 static final String W="http://schemas.openxmlformats.org/wordprocessingml/2006/main", C="http://schemas.openxmlformats.org/package/2006/content-types", R="http://schemas.openxmlformats.org/package/2006/relationships", OFF="http://schemas.openxmlformats.org/officeDocument/2006/relationships/", WORD="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml";
 static void ck(boolean ok)throws IOException{if(!ok)throw new IOException("DOCX outside safe text profile");}
 static int h(ByteBuffer b,int i){return b.getShort(i)&65535;}
 static long u(ByteBuffer b,int i){return b.getInt(i)&0xffffffffL;}
 static boolean eq(byte[] a,int i,int j,int n){if(i<0||j<0||i+n>a.length||j+n>a.length)return false;for(int k=0;k<n;k++)if(a[i+k]!=a[j+k])return false;return true;}
 static boolean parts(String s){for(String p:s.split("/",-1))if(p.isEmpty()||p.equals(".")||p.equals(".."))return false;return true;}
 static boolean contains(String s,String... needles){for(String n:needles)if(s.contains(n))return true;return false;}
 static Map<String,byte[]> unpack(byte[] raw)throws Exception{
  ck(raw!=null&&raw.length>=22&&raw.length<=MAX);ByteBuffer b=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);int e=raw.length-22;
  ck(u(b,e)==0x06054b50L&&h(b,e+4)==0&&h(b,e+6)==0&&h(b,e+20)==0);
  int count=h(b,e+10);long off=u(b,e+16);ck(count>=3&&count<=128&&h(b,e+8)==count&&off+u(b,e+12)==e);int offset=(int)off,pos=offset,total=0;
  Map<String,byte[]> entries=new HashMap<>();Set<String> folded=new HashSet<>();List<int[]> ranges=new ArrayList<>();
  for(int idx=0;idx<count;idx++){
   ck(pos+46<=e&&u(b,pos)==0x02014b50L);int needed=h(b,pos+6),flags=h(b,pos+8),method=h(b,pos+10),n=h(b,pos+28),x=h(b,pos+30),c=h(b,pos+32),disk=h(b,pos+34);long crc=u(b,pos+16),cs=u(b,pos+20),us=u(b,pos+24),ext=u(b,pos+38),lo=u(b,pos+42);int end=pos+46+n+x+c;
   ck(end<=e&&n>0&&x==0&&c==0&&disk==0&&needed<=20&&(flags==0||flags==8||flags==2048||flags==2056)&&(method==0||method==8));
   String name=new String(raw,pos+46,n,StandardCharsets.US_ASCII),low=name.toLowerCase(Locale.ROOT);
   ck(name.matches("[A-Za-z0-9_./\\[\\]-]{1,200}")&&parts(name)&&folded.add(low));ck(low.matches(".*\\.(xml|rels|png|jpg|jpeg|gif)"));
   long typ=(ext>>>16)&0xf000;ck((typ==0||typ==0x8000)&&(ext&16)==0&&!contains(low,"vba","activex","embedding","oleobject","encryptedpackage","encryptioninfo"));
   ck(us<=1048576&&us<=100*Math.max(cs,1)&&total+us<=MAX&&lo+30<=offset);total+=(int)us;int local=(int)lo;
   ck(u(b,local)==0x04034b50L&&h(b,local+26)==n&&h(b,local+28)==0&&eq(raw,local+4,pos+6,10)&&eq(raw,local+30,pos+46,n));
   int start=local+30+n;ck(start+cs<=offset);int stop=start+(int)cs,endLocal=stop;
   if((flags&8)!=0){ck(u(b,local+14)==0&&u(b,local+18)==0&&u(b,local+22)==0&&stop+16<=offset&&u(b,stop)==0x08074b50L&&eq(raw,stop+4,pos+16,12));endLocal=stop+16;}
   else ck(eq(raw,local+14,pos+16,12));
   ranges.add(new int[]{local,endLocal});byte[] data;
   if(method==0)data=Arrays.copyOfRange(raw,start,stop);
   else {Inflater inf=new Inflater(true);try{inf.setInput(raw,start,(int)cs);data=new byte[(int)us+1];int got=0;while(!inf.finished()&&got<data.length){int k=inf.inflate(data,got,data.length-got);if(k==0)break;got+=k;}ck(inf.finished()&&inf.getRemaining()==0&&got==us);data=Arrays.copyOf(data,got);}finally{inf.end();}}
   CRC32 z=new CRC32();z.update(data);ck(data.length==us&&z.getValue()==crc);entries.put(name,data);pos=end;
  }
  ck(pos==e);ranges.sort((a,c)->Integer.compare(a[0],c[0]));int cursor=0;for(int[] q:ranges){ck(q[0]==cursor);cursor=q[1];}ck(cursor==offset);return entries;
 }
 static List<Element> children(Element x){List<Element> out=new ArrayList<>();for(Node n=x.getFirstChild();n!=null;n=n.getNextSibling())if(n instanceof Element)out.add((Element)n);return out;}
 static boolean is(Element e,String ns,String name){return ns.equals(e.getNamespaceURI())&&name.equals(e.getLocalName());}
 static Element xml(byte[] raw)throws Exception{
  ck(raw!=null);String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw)).toString();if(s.startsWith("\ufeff"))s=s.substring(1);
  ck(!contains(s.toUpperCase(Locale.ROOT),"<!DOCTYPE","<!ENTITY"));
  DocumentBuilderFactory f=DocumentBuilderFactory.newInstance();f.setNamespaceAware(true);f.setExpandEntityReferences(false);
  f.setFeature("http://xml.org/sax/features/external-general-entities",false);
  f.setFeature("http://xml.org/sax/features/external-parameter-entities",false);
  DocumentBuilder db=f.newDocumentBuilder();db.setErrorHandler(new org.xml.sax.helpers.DefaultHandler(){public void error(org.xml.sax.SAXParseException x)throws org.xml.sax.SAXException{throw x;}public void fatalError(org.xml.sax.SAXParseException x)throws org.xml.sax.SAXException{throw x;}});db.setEntityResolver((pub,sys)->{throw new org.xml.sax.SAXException("External entity prohibited");});
  Element root=db.parse(new InputSource(new StringReader(s))).getDocumentElement();int[] count={0};depth(root,1,count);return root;
 }
 static void depth(Element e,int d,int[] count)throws Exception{ck(d<=64&&++count[0]<=20000);for(Element x:children(e))depth(x,d+1,count);}
 static String attr(Element x,String name){return x.getAttribute(name);}
 static class Reader{
  JSONArray out=new JSONArray();int page=1,total=0;
  void para(Element p,String loc)throws Exception{
   ck(out.length()<1000&&is(p,W,"p"));StringBuilder text=new StringBuilder();JSONArray breaks=new JSONArray();int start=page;
   for(Element r:children(p)){
    if(is(r,W,"pPr"))continue;ck(is(r,W,"r"));
    for(Element t:children(r)){
     if(is(t,W,"rPr"))continue;ck(children(t).isEmpty());
     if(is(t,W,"t"))text.append(t.getTextContent());
     else if(is(t,W,"tab"))text.append('\t');
     else if(is(t,W,"br")||is(t,W,"cr")){text.append('\n');if("page".equals(t.getAttributeNS(W,"type"))){page++;breaks.put(text.toString().getBytes(StandardCharsets.UTF_8).length);}}
     else ck(false);
    }
   }
   String value=text.toString();total+=value.getBytes(StandardCharsets.UTF_8).length;ck(total<=80000);
   out.put(new JSONObject().put("location",loc).put("text",value).put("explicit_page_start",start).put("explicit_page_end",page).put("explicit_break_utf8_offsets",breaks));
  }
 }
 public static JSONObject parse(byte[] raw)throws Exception{
  Map<String,byte[]> entries=unpack(raw);Element types=xml(entries.get("[Content_Types].xml"));ck(is(types,C,"Types"));Set<String> names=new HashSet<>();int main=0;
  for(Element x:children(types)){
   boolean def=is(x,C,"Default");ck(def||is(x,C,"Override"));String k=attr(x,def?"Extension":"PartName"),ct=attr(x,"ContentType");
   ck(!k.isEmpty()&&names.add(k.toLowerCase(Locale.ROOT))&&!ct.isEmpty()&&!contains(ct.toLowerCase(Locale.ROOT),"macro","vba","activex","oleobject"));if(k.equals("/word/document.xml")){ck(ct.equals(WORD));main++;}
  }
  ck(main==1);int mainrel=0;
  for(Map.Entry<String,byte[]> ent:entries.entrySet()){
   String name=ent.getKey(),lower=name.toLowerCase(Locale.ROOT);if(lower.endsWith(".xml")&&!name.equals("[Content_Types].xml")&&!name.equals("word/document.xml"))xml(ent.getValue());if(!lower.endsWith(".rels"))continue;
   Element root=xml(ent.getValue());ck(is(root,R,"Relationships"));Set<String> ids=new HashSet<>();
   for(Element x:children(root)){
    String id=attr(x,"Id"),target=attr(x,"Target"),kind=attr(x,"Type"),mode=x.hasAttribute("TargetMode")?attr(x,"TargetMode"):"Internal";
    ck(is(x,R,"Relationship")&&!id.isEmpty()&&ids.add(id)&&mode.equals("Internal")&&(kind.startsWith(OFF)||kind.equals(R+"/metadata/core-properties")||kind.equals(R+"/metadata/thumbnail")||kind.equals("http://schemas.microsoft.com/office/2007/relationships/stylesWithEffects"))&&target.matches("/?[A-Za-z0-9_./-]+"));
    String rel=target.startsWith("/")?target.substring(1):target;int sep=name.indexOf("/_rels/");ck(name.equals("_rels/.rels")||sep>=0);
    List<String> pp=new ArrayList<>();if(sep>=0){String src=name.substring(0,sep)+"/"+name.substring(sep+7,name.length()-5);ck(entries.containsKey(src));if(!target.startsWith("/"))pp.addAll(Arrays.asList(name.substring(0,sep).split("/")));}
    for(String part:rel.split("/",-1)){ck(!part.isEmpty()&&!part.equals("."));if(part.equals("..")){ck(!pp.isEmpty());pp.remove(pp.size()-1);}else pp.add(part);}
    String resolved=String.join("/",pp);ck(entries.containsKey(resolved));
    if(kind.equals(OFF+"officeDocument")){ck(name.equals("_rels/.rels")&&resolved.equals("word/document.xml"));mainrel++;}
   }
  }
  ck(mainrel==1);Element root=xml(entries.get("word/document.xml"));List<Element> cs=children(root);ck(is(root,W,"document")&&cs.size()==1&&is(cs.get(0),W,"body"));Reader r=new Reader();int pn=0,tn=0;
  for(Element el:children(cs.get(0))){
   if(is(el,W,"p"))r.para(el,"p"+(++pn));
   else if(is(el,W,"sectPr"))continue;
   else if(is(el,W,"tbl")){
    tn++;int rn=0;
    for(Element row:children(el)){
     if(is(row,W,"tblPr")||is(row,W,"tblGrid"))continue;ck(is(row,W,"tr"));rn++;int cn=0;
     for(Element cell:children(row)){
      if(is(cell,W,"trPr"))continue;ck(is(cell,W,"tc"));cn++;int pp=0;
      for(Element p:children(cell)){if(is(p,W,"tcPr"))continue;r.para(p,"t"+tn+"/r"+rn+"/c"+cn+"/p"+(++pp));}
      ck(pp>0);
     }ck(cn>0);
    }ck(rn>0);
   }else ck(false);
  }
  ck(r.out.length()>0);StringBuilder sha=new StringBuilder();for(byte v:MessageDigest.getInstance("SHA-256").digest(raw))sha.append(String.format(Locale.ROOT,"%02x",v&255));
  return new JSONObject().put("schema","docx-intake076-v1").put("source_sha",sha.toString()).put("part","word/document.xml").put("pagination","explicit_breaks_only_not_rendered_pages").put("blocks",r.out);
 }
}
