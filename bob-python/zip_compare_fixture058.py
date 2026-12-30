import io,zipfile
def make(entries):
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w') as z:
  for name,data in entries:
   i=zipfile.ZipInfo(name,date_time=(2020,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,data)
 return b.getvalue()
FILES={'old.zip':make([('same.txt','stable'),('changed.txt','a'),('removed.txt','old')]),'new.zip':make([('same.txt','stable'),('changed.txt','b'),('added.txt','new')]),'bad.zip':make([('../bad.txt','bad')])}
