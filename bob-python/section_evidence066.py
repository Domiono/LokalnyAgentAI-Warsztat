"""Conservative adjacent heading+paragraph context from the same real HTML parent.
Never combine headings from navigation, title, other sections or hidden markup.
Only full short visible paragraphs confirmed by the existing body collector.
"""
import re
from evidence_blocks import BLOCKS,VOID,SKIP,hidden_element
import web_terms059
HEADINGS={'h1','h2','h3','h4','h5','h6'}
PARENTS={'document','body','main','section','article','div'}
class Collector:
 def __init__(self):self.stack=[{'tag':'document','hidden':False,'main':False,'heading':None}];self.capture=None;self.rows=[];self.main_rows=[]
 def start(self,tag,attrs):
  parent=self.stack[-1];hidden=parent['hidden'] or tag in SKIP or hidden_element(tag,attrs) or attrs.get('role') in ('navigation','banner','contentinfo','complementary');main=parent['main'] or tag=='main' or attrs.get('role')=='main' or attrs.get('itemprop')=='articleBody'
  if self.capture is not None:
   if tag in BLOCKS and tag not in ('br',):self.capture['valid']=False
   if tag=='br' and not hidden:self.capture['parts'].append(' ')
  elif parent['tag'] in PARENTS:
   if tag in HEADINGS:parent['heading']=None
   if not hidden and tag in HEADINGS|{'p'} and (tag in HEADINGS or parent['heading'] is not None):
    self.capture={'depth':len(self.stack),'tag':tag,'parent':parent,'parts':[],'size':0,'valid':True,'main':main,'heading':parent['heading']}
   elif tag not in HEADINGS|{'p'} or hidden:parent['heading']=None
  if tag not in VOID:self.stack.append({'tag':tag,'hidden':hidden,'main':main,'heading':None})
 def data(self,text):
  if self.stack[-1]['hidden']:return
  c=self.capture
  if c is None:
   if text.strip():self.stack[-1]['heading']=None
   return
  c['size']+=len(text)
  if c['size']>1000:c['valid']=False
  if c['valid']:c['parts'].append(text)
 def end(self,tag):
  if tag in VOID:return
  found=next((i for i in range(len(self.stack)-1,0,-1) if self.stack[i]['tag']==tag),None)
  if found is None:return
  c=self.capture
  if c is not None and found<=c['depth']:
   self.capture=None
   if found==c['depth'] and c['valid']:
    text=' '.join(''.join(c['parts']).split())
    if c['tag'] in HEADINGS:
     c['parent']['heading']=text if 3<=len(text)<=120 else None
    elif 30<=len(text)<=340 and len(text.split())>=4:
     rows=self.main_rows if c['main'] else self.rows
     if len(rows)<64:rows.append({'heading':c['heading'],'body':text})
  del self.stack[found:]
 def result(self,body,main):
  actual=set(body);rows=self.main_rows if main else self.rows
  return [r for r in rows if r['body'] in actual]
def select(page,q,body,keys):
 if len(keys)<2:return None
 actual=set(body)
 for r in page.get('section_contexts066',[])[:64]:
  if not isinstance(r,dict):continue
  heading=r.get('heading');v=r.get('body')
  if not isinstance(heading,str) or not 3<=len(heading)<=120 or not isinstance(v,str) or v not in actual:continue
  h=web_terms059.local_words(heading);b=web_terms059.local_words(v)
  def matches(words):
   x,y=web_terms059.match(keys,words);return x|y
  hk,bk=matches(h),matches(b)
  # The heading must contribute a missing topic word; the real paragraph
  # must contribute a different criterion word. No heading-only proof.
  if hk|bk==keys and hk-bk and bk-hk:return heading,v
 return None
def saved_label(row):
 c=row.get('section_context066')
 if not isinstance(c,dict):return ''
 h=c.get('heading');idx=c.get('body_index');parts=row.get('excerpts');ids=row.get('citation_indexes')
 if not isinstance(h,str) or not 3<=len(h)<=120 or ' '.join(h.split())!=h or type(idx) is not int or not isinstance(parts,list) or not isinstance(ids,list) or idx not in ids or not 0<=idx<len(parts):return ''
 return 'Nagłówek sekcji (kontekst cytatu, nie potwierdzenie): „'+h+'”'
