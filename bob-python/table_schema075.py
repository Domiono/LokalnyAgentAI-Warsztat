"""Exact persisted HTML column-scope evidence and bounded dated-row admission."""
from decimal import Decimal
from datetime import date
import re
import page_evidence,public_web,web_terms059
from research_report068 import safe
UNITS="KiB|MiB|GiB|KB|MB|GB|TB|mm|cm|m|km|mg|g|kg|Hz|kHz|MHz|GHz|ms|s|W|kW|V|A|L|mL|PLN|zł|%|fps|count"
NUMBER=r"-?(?:0|[1-9][0-9]{0,8})(?:[.,][0-9]{1,6})?"
MEASURE=re.compile(r"("+NUMBER+r") ("+UNITS+r")")
HEADER=re.compile(r"([^()]{1,64}) \((" +UNITS+r")\)")
DATE=re.compile(r"(?<![\w-])[0-9]{4}-[0-9]{2}-[0-9]{2}(?![\w-])")
def value(cell,label=None):
    """Return exact scalar and unit. Bare scalar needs explicit scoped header."""
    h=HEADER.fullmatch(label) if label else None
    m=MEASURE.fullmatch(cell)
    if m:
        if h and m[2]!=h[2]:return None
        number,unit=m[1],m[2]
    elif h and re.fullmatch(NUMBER,cell):number,unit=cell,h[2]
    else:return None
    if unit=="count" and not re.fullmatch(r"(?:0|[1-9][0-9]{0,8})",number):return None
    return Decimal(number.replace(",",".")),unit
def valid_date(s):
    if not DATE.fullmatch(s):return False
    try:return date.fromisoformat(s).isoformat()==s
    except ValueError:return False
def scopes(capture):
    if not isinstance(capture,dict):return None
    rows=capture.get("tables")
    if not isinstance(rows,list):return None
    sc=capture.get("header_scope075",[])
    if not isinstance(sc,list) or not all(type(i) is int and 1<=i<=len(rows) for i in sc) or sorted(set(sc))!=sc:return None
    return set(sc)
def labels(cells,scoped):
    if not scoped:return [None]*len(cells)
    return [c if HEADER.fullmatch(c) else None for c in cells]
def matches(capture,q):
    # An explicit valid single ISO date is the sole new admission route.
    dates=DATE.findall(q);ds=dates[0] if len(dates)==1 else ""
    if not ds or not valid_date(ds):return []
    # Remove the exact user date before matching other exact, nonnumeric
    # tokens. Numeric quantities, quoted phrases and ranges remain held here.
    import research_numbers066
    remainder=DATE.sub(" ",q)
    nums,other,phrases=research_numbers066.constraints(remainder)
    keys=page_evidence.local_keys(remainder)
    if nums or other or phrases is None or phrases or not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return []
    sc=scopes(capture)
    if not sc or capture.get("limited") is not False or type(capture.get("skipped")) is not int or capture["skipped"]!=0:return []
    tables=capture["tables"]
    if not 1<=len(tables)<=2:return []
    out=[]
    for ti,rows in enumerate(tables,1):
        if ti not in sc:continue
        if not isinstance(rows,list) or not 2<=len(rows)<=8 or not all(isinstance(r,list) and 2<=len(r)<=6 and all(isinstance(c,str) and 1<=len(c)<=80 and c==public_web.clean(c,80) and safe(c) for c in r) for r in rows):return []
        h=rows[0]
        if len(set(h))!=len(h) or any(len(r)!=len(h) for r in rows):return []
        hs=labels(h,True)
        if not any(hs):continue
        for ri,cells in enumerate(rows[1:],2):
            # One full literal date cell only; date in heading or multiple
            # date contexts cannot qualify. Invalid/embedded dates are held.
            date_cells=[i for i,x in enumerate(cells) if DATE.search(x)]
            if len(date_cells)!=1 or cells[date_cells[0]]!=ds:continue
            vals=[value(c,l) for c,l in zip(cells,hs)]
            if not any(vals) or any(l and v is None for l,v in zip(hs,vals)):continue
            row_words=set().union(*(web_terms059.local_words(x) for i,(x,v) in enumerate(zip(cells,vals)) if i!=date_cells[0] and v is None))
            row_hits=keys&row_words
            if not row_hits:continue
            missing=keys-row_hits
            if missing:
                matching=[]
                for l,v in zip(hs,vals):
                    if l and v is not None and missing<=web_terms059.local_words(HEADER.fullmatch(l)[1]):matching.append(l)
                if len(matching)!=1:continue
            columns=[{"column":i+1,"label":l,"unit":v[1],"origin":"header_scope075" if not MEASURE.fullmatch(cells[i]) else "cell"} for i,(l,v) in enumerate(zip(hs,vals)) if l and v is not None]
            out.append({"table":ti,"row":ri,"cells":cells,"header_labels075":h,"unit_columns075":columns})
    return out[:3]
