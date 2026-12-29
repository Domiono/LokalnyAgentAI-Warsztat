"""Preserve original source ordinals and require saved read evidence for research."""
import public_web
def verified(anchor):
    if not isinstance(anchor,dict) or anchor.get("kind") not in ("grounded","history_search","research"):return []
    links=anchor.get("sources")
    if not isinstance(links,list):return []
    research=anchor["kind"]=="research";rows=anchor.get("read_sources")
    result=[]
    for i,url in enumerate(links[:(9 if anchor.get("research_bundle") is True else 3) if research else 4]):
        if not isinstance(url,str):continue
        try:public_web.validate(url)
        except (ValueError,TypeError,AttributeError):continue
        if research:
            if not isinstance(rows,list) or i>=len(rows):continue
            row=rows[i]
            if not isinstance(row,dict) or row.get("kind")!="web" or row.get("url")!=url:continue
            excerpts=row.get("excerpts")
            if not isinstance(excerpts,list) or not any(isinstance(x,str) and x.strip() for x in excerpts[:128]):continue
        result.append((i+1,url))
    return result
