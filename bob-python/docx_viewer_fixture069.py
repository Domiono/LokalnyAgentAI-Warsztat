"""Synthetic documents exclusively for trusted reader runtime checks."""
import io,zipfile
CT=b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
RELS=b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
START=b'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
END=b'</w:body></w:document>'
DOCUMENT=START+'<w:p><w:r><w:t>Próba 123 &amp; kot</w:t><w:tab/><w:t>Drugi</w:t></w:r></w:p><w:p><w:r><w:t>Wiersz drugi</w:t><w:br/><w:t>Koniec</w:t></w:r></w:p>'.encode()+END
EXPECTED="Próba 123 & kot\tDrugi\nWiersz drugi\nKoniec\n"
def archive(doc=DOCUMENT,rels=RELS,ct=CT,extra=()):
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  for k,v in (("[Content_Types].xml",ct),("_rels/.rels",rels),("word/document.xml",doc),*extra):z.writestr(k,v)
 return out.getvalue()
FILES={"01-good.docx":archive(),"02-external.docx":archive(b'<!DOCTYPE w:document [<!ENTITY x SYSTEM "file:///etc/passwd">]>'+START+b'<w:p><w:r><w:t>&x;</w:t></w:r></w:p>'+END),"03-bomb.docx":archive(START+b'<w:p><w:r><w:t>'+b'X'*(4*1024*1024)+b'</w:t></w:r></w:p>'+END),"04-invalid.docx":b'not ZIP',"05-external-rel.docx":archive(rels=RELS.replace(b'Target="word/document.xml"',b'Target="https://invalid.example/doc.xml" TargetMode="External"'))}
