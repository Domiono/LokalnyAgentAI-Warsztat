"""Read-only, deliberately bounded OPC profile. Data, not instructions."""
import hashlib,struct,re,zlib,xml.etree.ElementTree as ET
MAX=4*1024*1024
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
C='{http://schemas.openxmlformats.org/package/2006/content-types}'
R='{http://schemas.openxmlformats.org/package/2006/relationships}'
OFF='http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
WORD='application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml'
class Hold(ValueError): pass
def check(x):
    if not x: raise Hold('DOCX outside safe text profile')
def unpack(raw):
    check(type(raw) is bytes and 22<=len(raw)<=MAX)
    e=len(raw)-22
    check(raw[e:e+4]==b'PK\x05\x06')
    disk,cd,on,count,sz,offset,comment=struct.unpack_from('<HHHHIIH',raw,e+4)
    check(disk==cd==comment==0 and on==count and 3<=count<=128 and offset+sz==e)
    pos=offset; entries={}; folded=set(); ranges=[]; total=0
    for _ in range(count):
        check(pos+46<=e and raw[pos:pos+4]==b'PK\x01\x02')
        made,needed,flags,method,_,_,crc,cs,us,n,x,c,disk,_,ext,local=struct.unpack_from('<6H3I5H2I',raw,pos+4)
        end=pos+46+n+x+c
        check(end<=e and n and x==c==disk==0 and needed<=20 and flags in (0,8,0x800,0x808) and method in (0,8))
        name=raw[pos+46:pos+46+n].decode('ascii','strict'); low=name.lower()
        check(re.fullmatch(r'[A-Za-z0-9_./\[\]-]{1,200}',name) and all(t not in ('','.','..') for t in name.split('/')) and low not in folded)
        check((ext>>16)&0xf000 in (0,0x8000) and not ext&0x10)
        check(not any(t in low for t in ('vba','activex','embedding','oleobject','encryptedpackage','encryptioninfo')))
        check(low.endswith(('.xml','.rels','.png','.jpg','.jpeg','.gif')))
        folded.add(low)
        check(us<=1024*1024 and us<=100*max(cs,1) and total+us<=MAX and local+30<=offset)
        total+=us
        check(raw[local:local+4]==b'PK\x03\x04')
        ln,lx=struct.unpack_from('<HH',raw,local+26)
        check(lx==0 and ln==n and raw[local+4:local+14]==raw[pos+6:pos+16] and raw[local+30:local+30+ln]==raw[pos+46:pos+46+n])
        start=local+30+ln;stop=start+cs
        check(stop<=offset)
        if flags&8:
            check(raw[local+14:local+26]==b'\0'*12 and stop+16<=offset and raw[stop:stop+4]==b'PK\x07\x08' and raw[stop+4:stop+16]==raw[pos+16:pos+28])
            end_local=stop+16
        else:
            check(raw[local+14:local+26]==raw[pos+16:pos+28]);end_local=stop
        ranges.append((local,end_local))
        compressed=raw[start:stop]
        if method==0: data=compressed
        else:
            dec=zlib.decompressobj(-15);data=dec.decompress(compressed,us+1)
            check(dec.eof and not dec.unused_data and not dec.unconsumed_tail)
        check(len(data)==us and zlib.crc32(data)==crc)
        entries[name]=data;pos=end
    check(pos==e)
    cursor=0
    for a,b in sorted(ranges):
        check(a==cursor);cursor=b
    check(cursor==offset)
    return entries
def xml(data):
    s=data.decode('utf-8-sig','strict')
    check(not re.search(r'<!DOCTYPE|<!ENTITY',s,re.I))
    root=ET.fromstring(s)
    stack=[(root,1)];n=0
    while stack:
        el,d=stack.pop();n+=1
        check(d<=64 and n<=20000)
        stack.extend((v,d+1) for v in el)
    return root
def parse(raw):
    try:
        entries=unpack(raw);types=xml(entries['[Content_Types].xml'])
        check(types.tag==C+'Types')
        names=set();main=0
        for x in types:
            check(x.tag in (C+'Default',C+'Override'))
            k=x.get('Extension') if x.tag==C+'Default' else x.get('PartName')
            ct=x.get('ContentType','');check(k and k.lower() not in names and ct and not any(s in ct.lower() for s in ('macro','vba','activex','oleobject')))
            names.add(k.lower())
            if k=='/word/document.xml':check(ct==WORD);main+=1
        check(main==1)
        mainrel=0
        for name,data in entries.items():
            if name.lower().endswith('.xml') and name not in ('[Content_Types].xml','word/document.xml'):xml(data)
            if name.lower().endswith('.rels'):
                check(name=='_rels/.rels' or '/_rels/' in name)
                root=xml(data);check(root.tag==R+'Relationships');ids=set()
                for x in root:
                    ident=x.get('Id');target=x.get('Target','');kind=x.get('Type','')
                    check(x.tag==R+'Relationship' and ident and ident not in ids and x.get('TargetMode','Internal')=='Internal' and (kind.startswith(OFF) or kind in (R[1:-1]+'/metadata/core-properties',R[1:-1]+'/metadata/thumbnail','http://schemas.microsoft.com/office/2007/relationships/stylesWithEffects')) and re.fullmatch(r'/?[A-Za-z0-9_./-]+',target))
                    ids.add(ident)
                    prefix='' if name=='_rels/.rels' else name.split('/_rels/')[0]+'/'
                    if prefix:check(prefix+name.split('/_rels/')[1][:-5] in entries)
                    parts=[] if target.startswith('/') or not prefix else prefix[:-1].split('/')
                    for part in target.lstrip('/').split('/'):
                        check(part not in ('','.'))
                        if part=='..':check(bool(parts));parts.pop()
                        else:parts.append(part)
                    resolved='/'.join(parts)
                    check(resolved in entries)
                    if kind==OFF+'officeDocument':check(name=='_rels/.rels' and resolved=='word/document.xml');mainrel+=1
        check(mainrel==1)
        root=xml(entries['word/document.xml']);check(root.tag==W+'document' and len(root)==1 and root[0].tag==W+'body')
        out=[]; page=1; total=0
        def para(p,loc):
            nonlocal page,total
            check(len(out)<1000 and p.tag==W+'p')
            pieces=[];breaks=[];start=page
            for r in p:
                if r.tag==W+'pPr':continue
                check(r.tag==W+'r')
                for t in r:
                    if t.tag==W+'rPr':continue
                    check(not len(t))
                    if t.tag==W+'t':pieces.append(t.text or '')
                    elif t.tag==W+'tab':pieces.append('\t')
                    elif t.tag in (W+'br',W+'cr'):
                        pieces.append('\n')
                        if t.get(W+'type')=='page':page+=1;breaks.append(len(''.join(pieces).encode('utf-8')))
                    else:check(False)
            text=''.join(pieces);total+=len(text.encode('utf-8'));check(total<=80000)
            out.append(dict(location=loc,text=text,explicit_page_start=start,explicit_page_end=page,explicit_break_utf8_offsets=breaks))
        pn=tn=0
        for el in root[0]:
            if el.tag==W+'p':pn+=1;para(el,f'p{pn}')
            elif el.tag==W+'sectPr':continue
            elif el.tag==W+'tbl':
                tn+=1;rn=0
                for row in el:
                    if row.tag in (W+'tblPr',W+'tblGrid'):continue
                    check(row.tag==W+'tr');rn+=1;cn=0
                    for cell in row:
                        if cell.tag==W+'trPr':continue
                        check(cell.tag==W+'tc');cn+=1;pp=0
                        for p in cell:
                            if p.tag==W+'tcPr':continue
                            pp+=1;para(p,f't{tn}/r{rn}/c{cn}/p{pp}')
                        check(pp>0)
                    check(cn>0)
                check(rn>0)
            else:check(False)
        check(bool(out))
        return dict(schema='docx-intake076-v1',source_sha=hashlib.sha256(raw).hexdigest(),part='word/document.xml',pagination='explicit_breaks_only_not_rendered_pages',blocks=out)
    except (KeyError,UnicodeError,ET.ParseError,struct.error,zlib.error,IndexError) as e:raise Hold('DOCX outside safe text profile') from e
def selected(root,path,expected_root,explicit=False):
    """Call only from trusted selection, never from document or model output."""
    import os
    check(explicit is True and type(path) is str and path.lower().endswith('.docx') and expected_root is not None)
    if os.name=='nt':from snapshot_windows070 import permitted
    else:from snapshot070 import permitted
    raw,sha=permitted(root,path,limit=MAX,expected_root=expected_root)
    receipt=parse(raw);check(receipt['source_sha']==sha)
    return receipt
