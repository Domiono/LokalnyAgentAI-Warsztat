"""Frozen synthetic unseen Polish read acceptance (never user documents)."""
import io,zipfile,hashlib
from docx_viewer_fixture069 import CT,RELS,START,END
NONCE='Zażółć gęślą: Latarnia 58317 & turkus'
EXPECTED=NONCE+'\tPole 73\nDrugi akapit: ścieżka Łódź\nKoniec 241\n'
NAME='QA073-Latarnia-58317.docx'
BAD_NAME='QA073-Bledny-241.docx'
DOC=START+('<w:p><w:r><w:t>'+NONCE.replace('&','&amp;')+'</w:t><w:tab/><w:t>Pole 73</w:t></w:r></w:p><w:p><w:r><w:t>Drugi akapit: ścieżka Łódź</w:t><w:br/><w:t>Koniec 241</w:t></w:r></w:p>').encode('utf-8')+END
# Fixed bytes, independent of clock and host platform.
stream=io.BytesIO()
with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
 for name,data in (('[Content_Types].xml',CT),('_rels/.rels',RELS),('word/document.xml',DOC)):
  info=zipfile.ZipInfo(name,(2027,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
FILES={NAME:stream.getvalue(),BAD_NAME:b'QA073 deliberate invalid DOCX, no ZIP'}
assert NONCE not in FILES[BAD_NAME].decode('ascii')
def sha(x):return hashlib.sha256(x).hexdigest()
