"""Deterministic narrow model/embedded-template overlay, no model launch."""
from pathlib import Path
D=Path(__file__).parent
p=D/'prior_paired_driver.py';s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a));s=s.replace(a,b)
replace("args.arm=='ministral'","args.arm=='bielik15'")
replace('def rendered(api,system,c):', '''def bind_shell(prompt,old_system,old_user,new_system,new_user):
 # Substitute two independently located literal spans simultaneously. No template guessing.
 spans=[]
 for old,new in ((old_system.rstrip(),new_system.rstrip()),(old_user,new_user)):
  must(bool(old) and prompt.find(old)>=0 and prompt.find(old)==prompt.rfind(old),'native template span ambiguity')
  a=prompt.index(old);spans.append((a,a+len(old),new))
 spans.sort();must(spans[0][1]<=spans[1][0],'native template span overlap')
 a,b,x=spans[0];c,d,y=spans[1];return prompt[:a]+x+prompt[b:c]+y+prompt[d:]
def rendered(api,system,c,template=None):''')
replace("must(system.rstrip() in prompt and m[1]['content'] in prompt,'template lost system/current context')", "must(system.rstrip() in prompt and m[1]['content'] in prompt,'template lost system/current context')\n if template is not None:\n  if 'prompt' not in template:\n   must(digest(prompt.encode())==template['reference']['prompt_sha256'],'prior exact embedded template prompt mismatch')\n   template.update(prompt=prompt,system=system,user=m[1]['content'])\n  else:must(prompt==bind_shell(template['prompt'],template['system'],template['user'],system,m[1]['content']),'native embedded template shell mismatch')")
replace("return ids,digest(prompt.encode()),digest(json.dumps(ids,separators=(',',':')).encode())", "th=digest(json.dumps(ids,separators=(',',':')).encode())\n if template is not None and not template.get('neutral_verified'):\n  must(len(ids)==template['reference']['prompt_tokens'] and th==template['reference']['tokens_sha256'],'prior exact embedded neutral token mismatch')\n  template['neutral_verified']=True\n return ids,digest(prompt.encode()),th")
replace("systems={'A':(bundle/'system.txt').read_text(),'C':(bundle/'sketch_system.txt').read_text()};grams={};rows=[];measure=[]\n def render(c,variant):return rendered(api,systems[variant],variant_payload(c,variant))", "systems={'A':(bundle/'system.txt').read_text(),'C':(bundle/'sketch_system.txt').read_text()};grams={};rows=[];measure=[];template={'reference':pins['reference']['bielik_neutral']}\n def render(c,variant):return rendered(api,systems[variant],variant_payload(c,variant),template)")
replace("'stop_type':x['stop_type'],'scored':False}","'stop_type':x['stop_type'],'scored':False,'embedded_template_shell_exact':True}")
replace("'tokens_sha256':th,**m}","'tokens_sha256':th,'embedded_template_shell_exact':True,**m}")
(D/'paired_driver.py').write_text(s)
p=D/'prior_score_paired.py';s=p.read_text()
replace("grammar=g.get('A')==pins['reference']['grammar_sha256']", "native=p.get('A',{});ref=pins['reference']['bielik_neutral'];template=(all(p.get(v,{}).get('embedded_template_shell_exact') is True for v in ('A','C')) and all(native.get(k)==ref[k] for k in ('prompt_sha256','tokens_sha256','prompt_tokens')) and all(x.get('embedded_template_shell_exact') is True for x in observed))\n grammar=g.get('A')==pins['reference']['grammar_sha256']")
replace('and pre and grammar and accounting and result.get','and pre and template and grammar and accounting and result.get')
(D/'score_paired.py').write_text(s)
