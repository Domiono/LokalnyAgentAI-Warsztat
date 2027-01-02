package pl.bob.collection;
import android.graphics.Canvas;import android.graphics.Color;import android.graphics.Paint;import android.graphics.Typeface;import android.graphics.pdf.PdfDocument;import java.io.*;import java.util.*;import org.json.*;
/** Exact A4 printable layout. Native Android runtime required; no printing/network. */
final class PrintPdf079 {
 static final int CAP=4000000;
 static void line(Canvas canvas,Paint paint,String s,int baseline)throws Exception{
  PrintReport079.need(baseline>=28&&baseline<=814&&paint.measureText(s)<=523);
  for(int i=0;i<s.length();i++){String g=String.valueOf(s.charAt(i));if(!" ".equals(g))PrintReport079.need(paint.hasGlyph(g));}
  canvas.drawText(s,36,baseline,paint);
 }
 static byte[] render(JSONObject layout)throws Exception{
  PrintReport079.need(CollectionRules.keys(layout,"schema","title","view","records","page_count","paper","pages")&&"bob.print_report.layout.1".equals(layout.getString("schema"))&&"A4-595x842pt".equals(layout.getString("paper")));
  JSONArray pages=layout.getJSONArray("pages");int n=layout.getInt("page_count");PrintReport079.need(n==pages.length()&&n>=1&&n<=40);
  Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);paint.setTypeface(Typeface.MONOSPACE);paint.setTextSize(10);paint.setColor(Color.BLACK);
  Paint.FontMetrics f=paint.getFontMetrics();PrintReport079.need(f.ascent>=-15&&f.descent<=5&&f.descent-f.ascent<=15);
  ByteArrayOutputStream data=new ByteArrayOutputStream();OutputStream bounded=new OutputStream(){public void write(int b)throws IOException{if(data.size()>=CAP)throw new IOException("PDF cap");data.write(b);}public void write(byte[] b,int off,int len)throws IOException{if(len<0||len>CAP-data.size())throw new IOException("PDF cap");data.write(b,off,len);}};
  PdfDocument doc=new PdfDocument();
  try{
   for(int i=0;i<n;i++){
    JSONObject v=pages.getJSONObject(i);JSONArray body=v.getJSONArray("body");PrintReport079.need(CollectionRules.keys(v,"number","body")&&v.getInt("number")==i+1&&body.length()<=44);
    PdfDocument.Page page=doc.startPage(new PdfDocument.PageInfo.Builder(595,842,i+1).create());
    try{Canvas c=page.getCanvas();c.drawColor(Color.WHITE);line(c,paint,layout.getString("title"),36);line(c,paint,layout.getString("view"),52);for(int j=0;j<body.length();j++)line(c,paint,body.getString(j),76+15*j);line(c,paint,"Strona "+(i+1)+" / "+n,814);}finally{doc.finishPage(page);}
   }
   PrintReport079.need(doc.getPages().size()==n);doc.writeTo(bounded);
  }finally{doc.close();}
  byte[] b=data.toByteArray();PrintReport079.need(b.length>8&&b[0]=='%'&&b[1]=='P'&&b[2]=='D'&&b[3]=='F'&&b[4]=='-');return b;
 }
}
