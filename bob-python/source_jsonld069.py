"""Bounded inert Schema.org article declarations tied to exact read URL.
No JSON-LD expansion, fetching context, arbitrary graph traversal or script execution.
"""
import json_values057,public_web,source_dates065
CAP=32768
MAX_SCRIPTS=8
TYPES={"Article","NewsArticle","BlogPosting","TechArticle"}
CONTEXT={"https://schema.org","https://schema.org/","http://schema.org","http://schema.org/"}
def collect(dates,text,url):
    if not isinstance(text,str) or len(text.encode("utf-8"))>CAP:return
    try:
        records=json_values057.records(text);key=public_web.validate(url)
    except (ValueError,TypeError,ArithmeticError,UnicodeError,RecursionError):return
    def string(path):
        kind,v=records.get(path,(None,None))
        return v if kind=="string" else None
    if string("/@context") not in CONTEXT or records.get("")!=("object",None):return
    prefixes=[""]
    if records.get("/@graph")==("array",None):
        prefixes.extend("/@graph/"+str(i) for i in range(32))
    for p in prefixes:
        if records.get(p)!=("object",None) or p and p+"/@context" in records or string(p+"/@type") not in TYPES:continue
        # The article itself must explicitly identify this exact public page.
        # An unrelated recommendation, publisher or parent graph is not proof.
        refs=[]
        for field in ("/url","/mainEntityOfPage"):
            loc=p+field
            if loc not in records:continue
            val=string(loc)
            if field=="/mainEntityOfPage" and records[loc]==("object",None):
                if loc+"/@context" in records:val=None
                else:val=string(loc+"/@id")
            refs.append(val)
        try:
            if not refs or any(public_web.validate(v)!=key for v in refs):continue
        except (ValueError,TypeError):continue
        for field,kind in (("datePublished","published"),("dateModified","updated")):
            loc=p+"/"+field
            if loc not in records:continue
            source_dates065.capture(dates,{"name":field,"content":string(loc)})
            dates[kind]["jsonld069"]=True
