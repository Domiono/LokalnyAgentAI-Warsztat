"""Small synthetic archive; traversal labels are inspected only, never extracted."""
import io,zipfile
def fixture():
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for name,data in [('readme.txt','hello'),('README.TXT','world'),('../outside.txt','synthetic'),('docs/','')]:
   i=zipfile.ZipInfo(name,date_time=(2020,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,data)
 return b.getvalue()
ZIP=fixture()
