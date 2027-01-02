"""Bounded QA synthetic visible report decoder. No app storage or network access."""
import json,xml.etree.ElementTree as ET
PREFIX='QA-PROOF-PAGE:'
KINDS={'legacy_getters_checked','default_off','enabled','disabled','review_visible','foreign_held_owner_retained','scope_changed_stale_held','draft_cancelled','explicit_run','worker_start','actual_receipt','wrong_held_no_artifact','verified_preview','explicit_saf_open','actual_saf_saved','actual_saf_cancelled','active_cancelled','preview_cancelled','failure'}
def strict_pairs(items):
 out={}
 for k,v in items:
  assert k not in out,'duplicate proof key';out[k]=v
 return out
def parse_page(text):
 assert type(text)==str and text.startswith(PREFIX) and len(text)<=4096
 x=json.loads(text[len(PREFIX):],object_pairs_hook=strict_pairs,parse_constant=lambda k:(_ for _ in ()).throw(ValueError(k)))
 assert type(x)==dict and set(x)=={'page','pages','events'} and type(x['page'])==type(x['pages'])==int and 1<=x['page']<=x['pages']<=15 and type(x['events'])==list and 1<=len(x['events'])<=4
 for q in x['events']:
  assert type(q)==dict and {'kind','task','generation','starts','scope'}<=set(q) and q['kind'] in KINDS and q['scope'] in ('d','e') and type(q['generation'])==type(q['starts'])==int and q['generation']>=0 and 0<=q['starts']<=6
 return x
def xml_page(raw):
 assert 0<len(raw)<=256*1024;root=ET.fromstring(raw);n=[x.get('text','') for x in root.iter('node') if x.get('package')=='pl.localagent.ai.bob' and x.get('text','').startswith(PREFIX)];assert len(n)==1;return parse_page(n[0])
def collect(pages,expected_count=None):
 assert type(pages)==list and 1<=len(pages)<=15 and all(p['pages']==len(pages) and p['page']==i for i,p in enumerate(pages,1));assert all(len(p['events'])==4 for p in pages[:-1]);rows=[r for p in pages for r in p['events']];assert 0<len(rows)<=60 and (expected_count is None or len(rows)==expected_count)
 assert all(a['starts']<=b['starts'] and a['generation']<=b['generation'] for a,b in zip(rows,rows[1:]));return rows
