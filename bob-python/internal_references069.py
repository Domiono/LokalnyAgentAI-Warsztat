"""Actual visible same-origin body links, separate from numbered navigation."""
from urllib.parse import unquote
import public_web
KEY="internal_refs069"
def eligible(url,base):
 try:
  h,path=public_web.validate(url);origin,_=public_web.validate(base)
  if h.removeprefix("www.")!=origin.removeprefix("www.") or public_web.validate(url)==public_web.validate(base):return False
  leaf=unquote(path,errors="strict").rstrip("/").rsplit("/",1)[-1].lower()
  return "." not in leaf or leaf.endswith((".html",".htm",".xhtml"))
 except (ValueError,TypeError):return False
def capture(raw,body,base):
 out=[];seen=set()
 for href,label,prefix in raw[:24]:
  if not isinstance(href,str) or not 1<=len(href)<=800 or href.startswith("#") or not 3<=len(label)<=100 or not 12<=len(prefix)<=340 or label not in prefix:continue
  try:url=public_web._resolve(base,href)
  except (ValueError,TypeError):continue
  if not eligible(url,base):continue
  context=next((v for v in body if v.startswith(prefix) and 30<=len(v)<=340),None)
  if context is None:continue
  key=public_web.validate(url)
  if key in seen:continue
  seen.add(key);out.append({"url":url,"label":label,"context":context})
  if len(out)==8:break
 return out
