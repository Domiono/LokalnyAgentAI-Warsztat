"""Small context-aware examples; generating these never executes a task."""
import public_web
RESEARCH="Czy do przeniesienia modelu z Blendera do Godot 4.8 lepiej użyć GLB czy osobnych plików glTF? Chcę zachować tekstury."
def source_index(anchor):
    if not isinstance(anchor,dict) or anchor.get("kind")!="research":return None
    links,rows=anchor.get("sources"),anchor.get("read_sources")
    if not isinstance(links,list) or not isinstance(rows,list):return None
    for i in (2,1,3):
        if i>min(len(links),len(rows)):continue
        row=rows[i-1];url=links[i-1]
        if not isinstance(row,dict) or row.get("kind")!="web" or row.get("url")!=url:continue
        excerpts=row.get("excerpts")
        if not isinstance(excerpts,list) or not any(isinstance(x,str) and x.strip() for x in excerpts):continue
        try:public_web.validate(url)
        except (ValueError,TypeError,AttributeError):continue
        return i
def starters(project_ready,anchor):
    options=[("Rozmowa i narzędzia","Co potrafisz?")]
    if project_ready:options.append(("Sprawdzenie projektu (tylko odczyt)","Sprawdź składnię projektu"))
    index=source_index(anchor)
    if index:options.append((f"Przeczytany fragment S{index}",f"Pokaż odczyt źródła S{index}"))
    else:options.append(("Przykładowe pytanie z internetu",RESEARCH))
    return [{"label":label,"message":message} for label,message in options[:3]]
