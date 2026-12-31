"""Actual visible body references only. No outgoing navigation or fetch here."""
import re
from urllib.parse import unquote
import public_web
KEY="external_refs068"
CUE=re.compile(r"\b(?:zrodlo|zrodla|bibliografia|publikacj\w*|badani\w*|raport\w*|reference\w*|source\w*|citation\w*|study|report)\b")
def eligible(url,origin):
    try:
        h,path=public_web.validate(url)
        if h.removeprefix("www.")==origin.removeprefix("www."):return False
        leaf=unquote(path,errors="strict").rstrip("/").rsplit("/",1)[-1].lower()
        return "." not in leaf or leaf.endswith((".html",".htm",".xhtml"))
    except (ValueError,TypeError):return False
def capture(raw,body,url):
    host,_=public_web.validate(url);out=[];seen=set()
    for href,label,prefix,cited in raw[:24]:
        if not isinstance(href,str) or not href.startswith(("https://","//")) or not 3<=len(label)<=100 or not 12<=len(prefix)<=340 or label not in prefix:continue
        if not cited and not CUE.search(public_web.fold(prefix)):continue
        if href.startswith("//"):href="https:"+href
        if not eligible(href,host):continue
        context=next((v for v in body if v.startswith(prefix) and 30<=len(v)<=340),None)
        if not context:continue
        key=public_web.validate(href)
        if key in seen:continue
        seen.add(key);out.append({"url":href,"label":label,"context":context})
        if len(out)==8:break
    return out
