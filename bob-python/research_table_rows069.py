"""Natural research on exact visible rectangular table rows.
All requested terms occur in one row, in separate labelled/value cells.
No inferred headers, merged cells, synthetic prose quotes or missing values.
"""
import page_evidence,public_web,research_numbers066,source_links053,goal_contract068 as contract
from research_report068 import safe
KEY="table_rows069"
def _legacy_matches(capture,q):
    keys=page_evidence.local_keys(q);nums=research_numbers066.constraints(q)
    if not 2<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return []
    if not isinstance(capture,dict) or capture.get("limited") is not False or type(capture.get("skipped")) is not int or capture["skipped"]!=0:return []
    tables=capture.get("tables")
    if not isinstance(tables,list) or not 1<=len(tables)<=2:return []
    out=[]
    for ti,rows in enumerate(tables,1):
        if not isinstance(rows,list) or not 2<=len(rows)<=8 or not all(isinstance(r,list) and 2<=len(r)<=6 and all(isinstance(c,str) and len(c)<=80 and c==public_web.clean(c,80) for c in r) for r in rows) or any(len(r)!=len(rows[0]) for r in rows):return []
        for ri,cells in enumerate(rows[1:],2):
            if not all(cells) or not all(safe(c) for c in cells):continue
            groups=[]
            for c in cells:
                found=page_evidence.matches([c],keys)
                groups.append(found[0][0] if found else set())
            # Two different cells must contribute different requested terms;
            # at least one separate value-like nonmatching cell is retained.
            if set().union(*groups)!=keys or not any(a-b and b-a for i,a in enumerate(groups) for b in groups[i+1:]) or all(groups):continue
            if not research_numbers066.permits(" | ".join(cells),nums):continue
            out.append({"table":ti,"row":ri,"cells":cells})
    return out[:3]
def matches(capture,q):
    legacy=_legacy_matches(capture,q)
    if legacy:return legacy
    import table_schema075
    return table_schema075.matches(capture,q)
def line(m):
    text=f"Tabela {m['table']}, wiersz {m['row']}: "+" | ".join("„"+c.replace("|","∣")+"”" for c in m["cells"])
    if "header_labels075" in m:
        text+="\nJawne nagłówki kolumn: "+" | ".join("„"+x+"”" for x in m["header_labels075"])
        for c in m["unit_columns075"]:
            if c["origin"]=="header_scope075":text+=f"\nKolumna {c['column']}: jednostka z jawnego nagłówka — „{c['unit']}”."
    return text
def report(a,q):
    if not isinstance(a,dict) or a.get("kind")!="research":return "",[]
    rows=a.get("read_sources")
    if not isinstance(rows,list) or len(source_links053.verified(a))!=len(rows):return "",[]
    proof=[];out=[]
    for i,row in enumerate(rows,1):
        if row.get(KEY) is not True:continue
        for match in matches(row.get("table_capture"),q)[:2]:
            evidence={"source":i,"table":match["table"],"row":match["row"],"cell_digest":contract.digest(match["cells"])}
            if "header_labels075" in match:evidence.update(header_digest075=contract.digest(match["header_labels075"]),unit_columns075=match["unit_columns075"])
            proof.append(evidence)
            out.append(f"[S{i}] {row['url']}\n"+line(match))
    if not out:return "",[]
    return "Dopasowane komórki z tego samego rzeczywiście odczytanego wiersza tabeli (nie cytat z akapitu):\n"+"\n".join(out)+"\nNie łączę różnych wierszy ani nie potwierdzam prawdziwości, aktualności lub równoważności wartości.",proof
