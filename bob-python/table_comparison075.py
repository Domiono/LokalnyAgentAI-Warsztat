"""Bounded deterministic comparison of already-captured rectangular public tables.
Never infer column roles/units, dates, source truth or independence. Only exact
first-row labels and exact remaining row cells bind explicit numeric observations.
"""
from decimal import Decimal
import re
import public_web
from research_report068 import safe
from table_schema075 import value,labels,scopes,MEASURE,HEADER
MAX_PAIRS=6

def eligible(row):
    if not isinstance(row,dict) or row.get("kind")!="web" or row.get("table_rows069") is not True:return None
    t=row.get("table_capture")
    if not isinstance(t,dict) or t.get("limited") is not False or type(t.get("skipped")) is not int or t["skipped"]!=0:return None
    tables=t.get("tables")
    if not isinstance(tables,list) or not 1<=len(tables)<=2:return None
    sc=scopes(t)
    if sc is None:return None
    groups={}
    for ti,rows in enumerate(tables,1):
        if not isinstance(rows,list) or not 2<=len(rows)<=8 or not all(isinstance(r,list) and 2<=len(r)<=6 and all(isinstance(c,str) and 1<=len(c)<=80 and c==public_web.clean(c,80) and safe(c) for c in r) for r in rows):return None
        h=rows[0];width=len(h)
        if any(len(r)!=width for r in rows):return None
        if len(set(h))!=width or any(value(c) is not None for c in h):return None
        hs=labels(h,ti in sc)
        order=tuple(sorted(h));idx=[h.index(c) for c in order]
        if order in groups:groups[order]=None;continue
        keys={}
        for ri,cells in enumerate(rows[1:],2):
            vals=[value(cells[j],hs[j]) for j in idx]
            bad=any(hs[j] and v is None for j,v in zip(idx,vals))
            # An explicit measurement-column role is known even if this cell
            # is qualified, mismatched or invalid. Preserve its identity as an
            # unusable row, so another row with the same identity cannot look
            # unique merely because this measurement was rejected.
            roles=[v[1] if v is not None else HEADER.fullmatch(hs[j])[2] if hs[j] else None for j,v in zip(idx,vals)]
            # Require both measure role and a separate literal text ID;
            # never infer a role from a malformed unscoped cell.
            if not any(roles) or not any(role is None and any(ch.isalpha() for ch in cells[j]) for j,role in zip(idx,roles)):continue
            key=tuple(("v",role) if role is not None else ("k",cells[j]) for j,role in zip(idx,roles))
            if bad or key in keys:keys[key]=None;continue
            keys[key]={"table":ti,"row":ri,"labels":h,"cells":cells,"columns":idx,"values":vals,"header_units":hs}
        groups[order]=keys
    return groups

def compare(left,right):
    a,b=eligible(left),eligible(right)
    if a is None or b is None:return []
    out=[]
    for labels,left_rows in a.items():
        right_rows=b.get(labels)
        if not left_rows or not right_rows:continue
        for key,x in left_rows.items():
            y=right_rows.get(key)
            if x is None or y is None:continue
            for j,(v,w) in enumerate(zip(x["values"],y["values"])):
                if v is None or w is None or v[1]!=w[1]:continue
                def ref(r):
                    c=r["columns"][j]
                    return {"table":r["table"],"row":r["row"],"column":c+1,"labels":r["labels"],"cells":r["cells"],"value":r["cells"][c],"unit":r["values"][j][1],"unit_origin":"header_scope075" if r["header_units"][c] and not MEASURE.fullmatch(r["cells"][c]) else "cell"}
                out.append({"label":labels[j],"state":"same_value" if v[0]==w[0] else "different_values","left":ref(x),"right":ref(y)})
                if len(out)>MAX_PAIRS:return []
    # stable across reordered columns; exact original source/table/row/column ordinals
    return sorted(out,key=lambda x:(x["left"]["table"],x["left"]["row"],x["left"]["column"],x["right"]["table"],x["right"]["row"],x["right"]["column"]))

def report(i,left,j,right):
    if left.get("table_rows069") is not True or right.get("table_rows069") is not True:return ""
    pairs=compare(left,right)
    if not pairs:return "Nie znalazłem jednoznacznie odpowiadających sobie komórek w zapisanych tabelach. Nie wnioskuję o zgodności ani sprzeczności."
    out=["Porównuję zapisane komórki tabel o tych samych etykietach pierwszego wiersza, identycznych pozostałych komórkach identyfikujących wiersz i jednakowych jawnych jednostkach."]
    quote=lambda s:"„"+s+"”"
    for p in pairs:
        out.append(("Ta sama zadeklarowana wartość" if p["state"]=="same_value" else "Różne zadeklarowane wartości")+": "+quote(p["label"])+".")
        for n,r in ((i,p["left"]),(j,p["right"])):
            out.append(f"[S{n}] Tabela {r['table']}, wiersz {r['row']}, kolumna {r['column']}: "+quote(r["value"]))
            if r["unit_origin"]=="header_scope075":out.append("Jednostka z jawnego nagłówka kolumny: "+quote(r["unit"])+".")
            out.append("Pierwszy wiersz: "+" | ".join(map(quote,r["labels"]))+"; komórki: "+" | ".join(map(quote,r["cells"])))
    out.append("To dokładne porównanie zapisanych deklaracji, nie dowód prawdziwości, aktualności, niezależności ani sprzeczności źródeł. Nie pobierałem stron ponownie.")
    return "\n".join(out)
