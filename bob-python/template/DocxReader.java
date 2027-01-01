package pl.bob.docxviewer;

import java.io.*;
import java.util.*;
import java.util.zip.*;
import javax.xml.parsers.*;
import org.xml.sax.*;
import org.xml.sax.ext.DefaultHandler2;

/** Bounded, read-only OPC main-document text. No network, extraction or external entities. */
public final class DocxReader {
 public static final long FILE_LIMIT=16L*1024*1024, TOTAL_LIMIT=64L*1024*1024;
 private static final int XML_LIMIT=4*1024*1024, CHAR_LIMIT=500000, ENTRY_LIMIT=2048;
 private static final String W="http://schemas.openxmlformats.org/wordprocessingml/2006/main";
 private static final String REL="http://schemas.openxmlformats.org/package/2006/relationships";
 private static final String CT="http://schemas.openxmlformats.org/package/2006/content-types";
 private static final String OFFICE="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument";
 private static final String WORD="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml";
 static IOException bad(){return new IOException("Nieprawidłowy lub zbyt duży plik DOCX.");}
 public static void copy(InputStream in,OutputStream out)throws IOException{
  byte[] b=new byte[8192];long n=0;int k;while((k=in.read(b))!=-1){if(k==0)continue;n+=k;if(n>FILE_LIMIT)throw bad();out.write(b,0,k);}
 }
 static byte[] read(ZipFile zip,ZipEntry e)throws IOException{
  if(e==null||e.isDirectory()||e.getSize()<0||e.getSize()>XML_LIMIT)throw bad();
  try(InputStream in=zip.getInputStream(e);ByteArrayOutputStream out=new ByteArrayOutputStream()){
   byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1){if(out.size()+n>XML_LIMIT)throw bad();out.write(b,0,n);}
   if(out.size()!=e.getSize())throw bad();return out.toByteArray();
  }
 }
 static class Handler extends DefaultHandler2 {
  int depth=0,mode,matched=0,p=0,t=0,body=0,events=0;boolean root=false,seenBody=false;StringBuilder text=new StringBuilder();
  Handler(int m){mode=m;}
  void fail()throws SAXException{throw new SAXException("Nieprawidłowy lub zbyt złożony XML.");}
  void append(String s)throws SAXException{if(s.length()>CHAR_LIMIT-text.length())fail();text.append(s);}
  public void startDTD(String name,String publicId,String systemId)throws SAXException{fail();}
  public void startElement(String uri,String local,String q,Attributes a)throws SAXException{
   if(++depth>128||++events>200000)fail();
   if(depth==1){root= mode==0?CT.equals(uri)&&"Types".equals(local):mode==1?REL.equals(uri)&&"Relationships".equals(local):W.equals(uri)&&"document".equals(local);if(!root)fail();}
   if(mode==0&&depth==2&&CT.equals(uri)&&"Override".equals(local)&&"/word/document.xml".equals(a.getValue("PartName"))){if(!WORD.equals(a.getValue("ContentType")))fail();matched++;}
   if(mode==1&&depth==2&&REL.equals(uri)&&"Relationship".equals(local)&&OFFICE.equals(a.getValue("Type"))){String target=a.getValue("Target"),tm=a.getValue("TargetMode");if(!(target!=null&&(target.equals("word/document.xml")||target.equals("/word/document.xml")))||(tm!=null&&!tm.equals("Internal")))fail();matched++;}
   if(mode==2&&W.equals(uri)){
    if(depth==2&&"body".equals(local)){if(seenBody)fail();seenBody=true;body=depth;}
    if(body>0&&"p".equals(local)){if(p!=0)fail();p=depth;}
    if(p>0&&"t".equals(local)){if(t!=0)fail();t=depth;}
    if(p>0&&t==0&&"tab".equals(local))append("\t");
    if(p>0&&t==0&&("br".equals(local)||"cr".equals(local)))append("\n");
   }
  }
  public void characters(char[] ch,int start,int length)throws SAXException{if(mode==2&&t>0){if(length>CHAR_LIMIT-text.length())fail();text.append(ch,start,length);}}
  public void endElement(String uri,String local,String q)throws SAXException{
   if(mode==2&&W.equals(uri)){if(depth==t)t=0;if(depth==p){append("\n");p=0;}if(depth==body)body=0;}
   depth--;
  }
 }
 static Handler parse(byte[] bytes,int mode)throws Exception{
  SAXParserFactory f=SAXParserFactory.newInstance();f.setNamespaceAware(true);
  f.setFeature("http://xml.org/sax/features/external-general-entities",false);
  f.setFeature("http://xml.org/sax/features/external-parameter-entities",false);
  XMLReader r=f.newSAXParser().getXMLReader();
  r.setEntityResolver((pub,sys)->{throw new SAXException("Zewnętrzne encje niedozwolone.");});
  Handler h=new Handler(mode);r.setContentHandler(h);r.setErrorHandler(h);r.setProperty("http://xml.org/sax/properties/lexical-handler",h);
  r.parse(new InputSource(new ByteArrayInputStream(bytes)));
  if(!h.root||(mode!=2&&h.matched!=1)||(mode==2&&!h.seenBody))throw bad();return h;
 }
 public static String extract(File file)throws Exception{
  if(!file.isFile()||file.length()>FILE_LIMIT||file.length()<22)throw bad();
  try(ZipFile zip=new ZipFile(file)){
   if(zip.size()>ENTRY_LIMIT)throw bad();Set<String> names=new HashSet<>();long total=0;
   Enumeration<? extends ZipEntry> en=zip.entries();
   while(en.hasMoreElements()){
    ZipEntry e=en.nextElement();String name=e.getName();long size=e.getSize(),cs=e.getCompressedSize();
    if(name.length()>500||name.startsWith("/")||name.contains("\\")||name.contains(":")||Arrays.asList(name.split("/")).contains("..")||!names.add(name)||size<0||cs<0||size>TOTAL_LIMIT-total)throw bad();
    total+=size;
   }
   parse(read(zip,zip.getEntry("[Content_Types].xml")),0);parse(read(zip,zip.getEntry("_rels/.rels")),1);
   return parse(read(zip,zip.getEntry("word/document.xml")),2).text.toString();
  }
 }
}
