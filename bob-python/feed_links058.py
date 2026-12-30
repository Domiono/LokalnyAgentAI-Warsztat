"""Un-read feed article links: distinct from verified source citations."""
import re
import public_web

def links(a):
 if not isinstance(a,dict) or a.get('kind')!='search' or a.get('scope')!='feed' or not isinstance(a.get('links'),list):return []
 try:host,_=public_web.validate(a.get('query'));origin=host.removeprefix('www.')
 except (ValueError,TypeError,AttributeError):return []
 out=[];seen=set()
 for n,row in enumerate(a['links'][:5],1):
  if not isinstance(row,dict) or not isinstance(row.get('url'),str) or not isinstance(row.get('snippet'),str) or 'Tylko metadane; nie odczytałem artykułu.' not in row['snippet']:continue
  url=row['url']
  try:
   h,p=public_web.validate(url)
   if h.removeprefix('www.')!=origin or '%' in p or re.search(r'(?i)\.(?:zip|tar|gz|exe|apk|dmg|msi|pdf|mp[34]|xml|atom|rss)$',p) or url==a['query']:continue
  except (ValueError,TypeError):continue
  if url not in seen:out.append({'number':n,'url':url});seen.add(url)
 return out
