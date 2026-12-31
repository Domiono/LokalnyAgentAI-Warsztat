import inspect,public_web
src=inspect.getsource(public_web.read_url)
assert src.count('def read_url(url):')==1 and src.count('                location=r.getheader("Location")')==1 and src.count('            return extract(read_body(r,cap,deadline),url,content_type)')==1
src=src.replace('def read_url(url):','def read_url(url, *, capture_html=None):')
src=src.replace('                location=r.getheader("Location")','                if capture_html is not None:raise ValueError("Public capture requires exact URL.")\n                location=r.getheader("Location")')
src=src.replace('            if mime=="application/json" and not json_document069.eligible(url):','            if capture_html is not None and mime!="text/html":raise ValueError("Public capture requires HTML.")\n            if mime=="application/json" and not json_document069.eligible(url):')
src=src.replace('            return extract(read_body(r,cap,deadline),url,content_type)','            raw=read_body(r,cap,deadline)\n            result=extract(raw,url,content_type)\n            if capture_html is not None:\n                research_stop059.check()\n                capture_html(url,raw,content_type,result)\n            return result')
assert src.count('        try:\n            import json_document069')==1 and src.count('        finally:conn.close()')==1
src=src.replace('        try:\n            import json_document069','        r=None\n        try:\n            import json_document069')
src=src.replace('        finally:conn.close()','        finally:\n            try:\n                if capture_html is not None and r is not None:r.close()\n            finally:conn.close()')
exec(compile(src,"proposed_public_web_hook070.py","exec"),public_web.__dict__)
