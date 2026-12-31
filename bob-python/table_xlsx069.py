"""Actual local editable OpenXML from exact retained chat table; no formulas/macros."""
import base64,hashlib,html,io,re,zipfile
from fractions import Fraction
from natural_chat import fold
from text_workshop065 import digest
from chat_table065 import retained
from chat_calculator065 import fmt
from personal_memory import sensitive
from project_read import scrub
KEY="table_xlsx069";LIMIT=128*1024
MIME="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
HOLD="Nie potwierdziłem jednej wklejonej tabeli lub zakresu arkusza. Wklej dane po „Dane do analizy:”. Nie zapisałem ani nie wysłałem żadnego pliku."
TOTAL_HOLD="Nie dodałem sum. Tabela zawiera już wiersz wyglądający na podsumowanie; nie chcę policzyć go drugi raz. Możesz przygotować arkusz bez sum."
LEAD=re.compile(r"^(?:(?:a |to |teraz |prosze )?(?:przygotuj|zrob|utworz|zapisz|eksportuj|wyeksportuj|daj) (?:mi )?(?:(?:te dane|(?:te |wklejona )?tabele|wklejone dane) (?:do excela|jako (?:arkusz excela|plik xlsx|arkusz|xlsx))|(?:z (?:tej tabeli|tych danych|tego)) (?:arkusz(?: excela| excel| kalkulacyjny)?|plik xlsx)|(?:arkusz(?: excela| excel| kalkulacyjny)?|plik xlsx)(?: z (?:tej tabeli|tych danych))?|(?:tabele|dane) do excela))")
TOTAL=re.compile(r"(?:z sumami|z wierszem sum|z suma kazdej kolumny|z sumami kolumn|z podsumowaniem sum)")
AGG=re.compile(r"^(?:razem|suma|ogolem|total|subtotal|podsumowanie)(?:$|[ _-])")
NS="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG="http://schemas.openxmlformats.org/package/2006/relationships"
XML='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
TYPES=XML+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>'
ROOT_RELS=XML+f'<Relationships xmlns="{PKG}"><Relationship Id="rId1" Type="{REL}/officeDocument" Target="xl/workbook.xml"/></Relationships>'
WORKBOOK=XML+f'<workbook xmlns="{NS}" xmlns:r="{REL}"><sheets><sheet name="Dane" sheetId="1" r:id="rId1"/></sheets></workbook>'
WORKBOOK_RELS=XML+f'<Relationships xmlns="{PKG}"><Relationship Id="rId1" Type="{REL}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="{REL}/styles" Target="styles.xml"/></Relationships>'
STYLES=XML+f'<styleSheet xmlns="{NS}"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FF153B43"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFDDEEF0"/><bgColor indexed="64"/></patternFill></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'
def request(text):
    if not isinstance(text,str) or len(text)>400:return None
    t=" ".join(fold(text).split()).rstrip(" .!?");m=LEAD.match(t)
    if not m:return None
    if sensitive(text) or scrub(text)!=text:return "hold"
    tail=t[m.end():].strip()
    if not tail:return "plain"
    if TOTAL.fullmatch(tail):return "totals"
    return "hold"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def decimal(v):
    s=fmt(v).replace(",",".")
    if not re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?",s):raise ValueError(HOLD)
    return s
def precise_as_text(s):return len(s.strip("-").replace(".","").lstrip("0"))>15
def esc(s):return html.escape(s,quote=True)
def cell(ref,s,style=False,text=True):
    attr=f' r="{ref}"'+(' s="1"' if style else '')
    if text:return '<c'+attr+' t="inlineStr"><is><t xml:space="preserve">'+esc(s)+'</t></is></c>'
    return '<c'+attr+'><v>'+s+'</v></c>'
def workbook(data,totals):
    header,rows=data
    if type(totals) is not bool:raise ValueError(HOLD)
    if totals and any(AGG.match(fold(label)) for label,_ in rows):raise ValueError(TOTAL_HOLD)
    out=[];count=0
    def line(i,values,style=False):
        nonlocal count
        cells=[]
        for j,v in enumerate(values):
            ref=chr(65+j)+str(i)
            if isinstance(v,str):cells.append(cell(ref,v,style))
            else:
                s=decimal(v);high=precise_as_text(s);count+=high
                cells.append(cell(ref,s,style,high))
        out.append(f'<row r="{i}">'+''.join(cells)+'</row>')
    line(1,header,True)
    for i,(label,values) in enumerate(rows,2):line(i,[label,*values])
    if totals:line(len(rows)+2,["Razem",*[sum((r[1][j] for r in rows),Fraction(0)) for j in range(len(header)-1)]],True)
    sheet=XML+f'<worksheet xmlns="{NS}"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols><col min="1" max="1" width="28" customWidth="1"/><col min="2" max="{len(header)}" width="22" customWidth="1"/></cols><sheetData>'+''.join(out)+'</sheetData></worksheet>'
    parts={"[Content_Types].xml":TYPES,"_rels/.rels":ROOT_RELS,"xl/workbook.xml":WORKBOOK,"xl/_rels/workbook.xml.rels":WORKBOOK_RELS,"xl/styles.xml":STYLES,"xl/worksheets/sheet1.xml":sheet}
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_STORED) as z:
        for name,value in parts.items():
            item=zipfile.ZipInfo(name,(1980,1,1,0,0,0));item.compress_type=zipfile.ZIP_STORED;z.writestr(item,value.encode("utf-8"))
    data=stream.getvalue()
    if not 1<=len(data)<=LIMIT:raise ValueError(HOLD)
    return data,count
def authorized(chat,a,m):
    import json
    rows=chat.db.execute("SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 40").fetchall()
    for i,(role,text,reset,detail) in enumerate(rows):
        if reset:break
        if role!="user" or digest(text)!=m["request_sha"] or request(text)!=("totals" if m["totals"] else "plain") or i+1>=len(rows):continue
        r,_,reset,detail=rows[i+1]
        if r!="assistant" or reset or not detail:continue
        try:p=json.loads(detail)
        except (ValueError,TypeError):continue
        if isinstance(p,dict) and p.get("kind")=="chat_table065" and p.get("digest065")==a.get("digest065"):return True
    return False
def captured(chat,a):
    try:
        if not isinstance(a,dict) or a.get("kind")!="chat_table065":return None
        m=a.get(KEY)
        if not isinstance(m,dict) or set(m)!={"totals","request_sha","sha","precision_text"} or type(m["totals"]) is not bool or type(m["precision_text"]) is not int or not authorized(chat,a,m):return None
        old=retained(chat,a)
        if old is None:return None
        raw,count=workbook(old,m["totals"])
        return raw if count==m["precision_text"] and sha(raw)==m["sha"] else None
    except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError,RecursionError):return None
def handle(chat,text,mode,a):
    old=retained(chat,a);chat.add("user",text if not sensitive(text) and scrub(text)==text else "[Pominięto prywatny zakres arkusza]")
    prior={"kind":"chat_table065","digest065":a["digest065"]} if old is not None else None
    if mode=="hold" or old is None:return chat.result(HOLD,anchor=prior)
    try:
        totals=mode=="totals";raw,count=workbook(old,totals)
        anchor={**prior,KEY:{"totals":totals,"request_sha":digest(text),"sha":sha(raw),"precision_text":count}}
        if captured(chat,anchor)!=raw:return chat.result(HOLD,anchor=prior)
        report=f"Przygotowałem edytowalny arkusz XLSX: {len(old[1])} rekordów, {len(old[0])} kolumn"+(" i dodatkowy wiersz dokładnych sum." if totals else ". Bez dodatkowych obliczeń.")
        if totals:report+=" Wiersz sum zawiera obliczone wartości, nie przelicza się sam po edycji."
        if count:report+=f" {count} wartości o ponad 15 cyfrach zapisano jako tekst, aby Excel nie zaokrąglił cyfr."
        return chat.result(report+" Zapisz plik poniżej. Bez makr, formuł i wysyłania danych; niczego nie zmieniłem w projekcie.",anchor=anchor)
    except ValueError as e:return chat.result(TOTAL_HOLD if str(e)==TOTAL_HOLD else HOLD,anchor=prior)
