package pl.localagent.ai;
import java.util.*;import java.util.regex.*;import java.util.zip.*;import java.io.*;import java.nio.charset.StandardCharsets;import org.json.*;
/** Actual local editable OpenXML from retained chat table; no formulas/macros. */
final class TableXlsx069{
 static final int LIMIT=128*1024;
 static final String KEY="table_xlsx069";
 static final String MIME="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
 static final String HOLD="Nie potwierdziłem jednej wklejonej tabeli lub zakresu arkusza. Wklej dane po „Dane do analizy:”. Nie zapisałem ani nie wysłałem żadnego pliku.";
 static final String TOTAL_HOLD="Nie dodałem sum. Tabela zawiera już wiersz wyglądający na podsumowanie; nie chcę policzyć go drugi raz. Możesz przygotować arkusz bez sum.";
 static final String NS="http://schemas.openxmlformats.org/spreadsheetml/2006/main";
 static final String XML="<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>";
 static final String TYPES="<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?><Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"><Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/><Default Extension=\"xml\" ContentType=\"application/xml\"/><Override PartName=\"/xl/workbook.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml\"/><Override PartName=\"/xl/worksheets/sheet1.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/><Override PartName=\"/xl/styles.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml\"/></Types>";
 static final String ROOT_RELS="<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?><Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"xl/workbook.xml\"/></Relationships>";
 static final String WORKBOOK="<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?><workbook xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\" xmlns:r=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships\"><sheets><sheet name=\"Dane\" sheetId=\"1\" r:id=\"rId1\"/></sheets></workbook>";
 static final String WORKBOOK_RELS="<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?><Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet\" Target=\"worksheets/sheet1.xml\"/><Relationship Id=\"rId2\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles\" Target=\"styles.xml\"/></Relationships>";
 static final String STYLES="<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?><styleSheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\"><fonts count=\"2\"><font><sz val=\"11\"/><name val=\"Calibri\"/></font><font><b/><sz val=\"11\"/><color rgb=\"FF153B43\"/><name val=\"Calibri\"/></font></fonts><fills count=\"3\"><fill><patternFill patternType=\"none\"/></fill><fill><patternFill patternType=\"gray125\"/></fill><fill><patternFill patternType=\"solid\"><fgColor rgb=\"FFDDEEF0\"/><bgColor indexed=\"64\"/></patternFill></fill></fills><borders count=\"1\"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count=\"1\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\"/></cellStyleXfs><cellXfs count=\"2\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\" xfId=\"0\"/><xf numFmtId=\"0\" fontId=\"1\" fillId=\"2\" borderId=\"0\" xfId=\"0\" applyFont=\"1\" applyFill=\"1\"/></cellXfs><cellStyles count=\"1\"><cellStyle name=\"Normal\" xfId=\"0\" builtinId=\"0\"/></cellStyles></styleSheet>";
 static final Pattern LEAD=Pattern.compile("^(?:(?:a |to |teraz |prosze )?(?:przygotuj|zrob|utworz|zapisz|eksportuj|wyeksportuj|daj) (?:mi )?(?:(?:te dane|(?:te |wklejona )?tabele|wklejone dane) (?:do excela|jako (?:arkusz excela|plik xlsx|arkusz|xlsx))|(?:z (?:tej tabeli|tych danych|tego)) (?:arkusz(?: excela| excel| kalkulacyjny)?|plik xlsx)|(?:arkusz(?: excela| excel| kalkulacyjny)?|plik xlsx)(?: z (?:tej tabeli|tych danych))?|(?:tabele|dane) do excela))");
 static final Pattern TOTAL=Pattern.compile("(?:z sumami|z wierszem sum|z suma kazdej kolumny|z sumami kolumn|z podsumowaniem sum)");
 static final Pattern AGG=Pattern.compile("^(?:razem|suma|ogolem|total|subtotal|podsumowanie)(?:$|[ _-])");
 static String request(String text){
  if(text==null||text.length()>400)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$","");
  Matcher m=LEAD.matcher(t);if(!m.find())return null;
  if(PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))return "hold";
  String tail=t.substring(m.end()).trim();return tail.isEmpty()?"plain":TOTAL.matcher(tail).matches()?"totals":"hold";
 }
 static String decimal(ChatCalculator065.R v){String s=v.fmt().replace(',','.');if(!s.matches("-?[0-9]+(?:\\.[0-9]+)?"))throw new IllegalArgumentException(HOLD);return s;}
 static boolean precisionText(String s){return s.replace("-","").replace(".","").replaceFirst("^0+","").length()>15;}
 static String escape(String text){return text.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\"","&quot;").replace("'","&#x27;");}
 static String cell(String ref,String s,boolean style,boolean text){
  String attr=" r=\""+ref+"\""+(style?" s=\"1\"":"");return text?"<c"+attr+" t=\"inlineStr\"><is><t xml:space=\"preserve\">"+escape(s)+"</t></is></c>":"<c"+attr+"><v>"+s+"</v></c>";
 }
 static final class Book{byte[] bytes;int precision;Book(byte[] b,int p){bytes=b;precision=p;}}
 static Book workbook(ChatTable065.Data data,boolean totals)throws Exception{
  if(data==null||data.labels.size()!=data.values.size())throw new IllegalArgumentException(HOLD);
  if(totals)for(String label:data.labels)if(AGG.matcher(NaturalChat.fold(label)).find())throw new IllegalArgumentException(TOTAL_HOLD);
  StringBuilder rows=new StringBuilder("<row r=\"1\">");
  for(int j=0;j<data.header.size();j++)rows.append(cell(Character.toString((char)('A'+j))+"1",data.header.get(j),true,true));rows.append("</row>");
  int precision=0,n=data.values.size();List<ChatCalculator065.R> sums=new ArrayList<>();for(int j=1;j<data.header.size();j++)sums.add(ChatCalculator065.number("0"));
  for(int i=0;i<n;i++){
   int row=i+2;rows.append("<row r=\"").append(row).append("\">").append(cell("A"+row,data.labels.get(i),false,true));
   for(int j=0;j<data.values.get(i).size();j++){ChatCalculator065.R v=data.values.get(i).get(j);String s=decimal(v);boolean high=precisionText(s);if(high)precision++;
    rows.append(cell(Character.toString((char)('B'+j))+row,s,false,high));if(totals)sums.set(j,sums.get(j).op("+",v));
   }rows.append("</row>");
  }
  if(totals){int row=n+2;rows.append("<row r=\"").append(row).append("\">").append(cell("A"+row,"Razem",true,true));for(int j=0;j<sums.size();j++){String s=decimal(sums.get(j));boolean high=precisionText(s);if(high)precision++;rows.append(cell(Character.toString((char)('B'+j))+row,s,true,high));}rows.append("</row>");}
  String sheet=XML+"<worksheet xmlns=\""+NS+"\"><sheetViews><sheetView workbookViewId=\"0\"><pane ySplit=\"1\" topLeftCell=\"A2\" activePane=\"bottomLeft\" state=\"frozen\"/></sheetView></sheetViews><cols><col min=\"1\" max=\"1\" width=\"28\" customWidth=\"1\"/><col min=\"2\" max=\""+data.header.size()+"\" width=\"22\" customWidth=\"1\"/></cols><sheetData>"+rows+"</sheetData></worksheet>";
  Map<String,String> parts=new LinkedHashMap<>();parts.put("[Content_Types].xml",TYPES);parts.put("_rels/.rels",ROOT_RELS);parts.put("xl/workbook.xml",WORKBOOK);parts.put("xl/_rels/workbook.xml.rels",WORKBOOK_RELS);parts.put("xl/styles.xml",STYLES);parts.put("xl/worksheets/sheet1.xml",sheet);
  ByteArrayOutputStream out=new ByteArrayOutputStream();
  try(ZipOutputStream zip=new ZipOutputStream(out)){for(Map.Entry<String,String> e:parts.entrySet()){byte[] raw=e.getValue().getBytes(StandardCharsets.UTF_8);ZipEntry item=new ZipEntry(e.getKey());item.setTime(315532800000L);item.setMethod(ZipEntry.STORED);item.setSize(raw.length);item.setCompressedSize(raw.length);CRC32 crc=new CRC32();crc.update(raw);item.setCrc(crc.getValue());zip.putNextEntry(item);zip.write(raw);zip.closeEntry();}}
  byte[] bytes=out.toByteArray();if(bytes.length<1||bytes.length>LIMIT)throw new IllegalArgumentException(HOLD);return new Book(bytes,precision);
 }
 static boolean authorized(JSONArray h,JSONObject a,JSONObject m)throws Exception{
  for(int i=h.length()-1;i>=Math.max(1,h.length()-40);i--){JSONObject row=h.optJSONObject(i);if(row==null||row.optBoolean("context_reset"))break;
   if(!"user".equals(row.optString("role"))||!TextWorkshop065.digest(row.optString("content")).equals(m.optString("request_sha"))||!Objects.equals(request(row.optString("content")),m.getBoolean("totals")?"totals":"plain"))continue;
   JSONObject prev=h.optJSONObject(i-1);if(prev==null||prev.optBoolean("context_reset")||!"assistant".equals(prev.optString("role")))continue;JSONObject pa=prev.optJSONObject("anchor");
   if(pa!=null&&"chat_table065".equals(pa.optString("kind"))&&Objects.equals(pa.optString("digest065",null),a.optString("digest065",null)))return true;
  }return false;
 }
 static byte[] captured(JSONArray history,JSONObject a){
  try{
   if(a==null||!"chat_table065".equals(a.optString("kind")))return null;
   JSONObject m=a.optJSONObject(KEY);if(m==null||m.length()!=4||!(m.opt("totals") instanceof Boolean)||!(m.opt("precision_text") instanceof Integer)||!authorized(history,a,m))return null;
   ChatTable065.Data old=ChatTable065.retained(history,a);if(old==null)return null;
   Book b=workbook(old,m.getBoolean("totals"));return b.precision==m.getInt("precision_text")&&ArtifactPhoto.sha(b.bytes).equals(m.optString("sha"))?b.bytes:null;
  }catch(Exception e){return null;}
 }
 static TextWorkshop065.Result prepare(JSONArray history,JSONObject a,String text,String mode)throws Exception{
  ChatTable065.Data old=ChatTable065.retained(history,a);
  JSONObject prior=old==null?null:new JSONObject().put("kind","chat_table065").put("digest065",a.getString("digest065"));
  if("hold".equals(mode)||old==null)return new TextWorkshop065.Result(HOLD,prior);
  try{
   boolean totals=mode.equals("totals");Book b=workbook(old,totals);
   JSONObject anchor=new JSONObject(prior.toString()).put(KEY,new JSONObject().put("totals",totals).put("request_sha",TextWorkshop065.digest(text)).put("sha",ArtifactPhoto.sha(b.bytes)).put("precision_text",b.precision));
   JSONArray withUser=new JSONArray(history.toString());withUser.put(new JSONObject().put("role","user").put("content",text));if(!Arrays.equals(b.bytes,captured(withUser,anchor)))return new TextWorkshop065.Result(HOLD,prior);
   String answer="Przygotowałem edytowalny arkusz XLSX: "+old.values.size()+" rekordów, "+old.header.size()+" kolumn"+(totals?" i dodatkowy wiersz dokładnych sum.":". Bez dodatkowych obliczeń.");
   if(totals)answer+=" Wiersz sum zawiera obliczone wartości, nie przelicza się sam po edycji.";
   if(b.precision>0)answer+=" "+b.precision+" wartości o ponad 15 cyfrach zapisano jako tekst, aby Excel nie zaokrąglił cyfr.";
   return new TextWorkshop065.Result(answer+" Zapisz plik poniżej. Bez makr, formuł i wysyłania danych; niczego nie zmieniłem w projekcie.",anchor);
  }catch(IllegalArgumentException e){return new TextWorkshop065.Result(TOTAL_HOLD.equals(e.getMessage())?TOTAL_HOLD:HOLD,prior);}
 }
}
