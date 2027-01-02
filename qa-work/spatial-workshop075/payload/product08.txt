"""Isolated default-off typed spatial goal adapter. Never accept model authority.
Use existing AssemblyReview ownership and verified export. No project or network writer.
"""
from assembly_review071 import AssemblyReview,need,c
from spatial_assembly075 import strict_plan,prepare
class SpatialReview075(AssemblyReview):
 def offer(self,*a,**k):raise ValueError('ordinary geometry uses its existing separate review owner')
 def offer_revision(self,*a,**k):raise ValueError('spatial revision requires new independently approved objective')
 def offer_spatial(self,text,scope,spec,*,explicit=False):
  need(self.enabled and explicit is True)
  approved=prepare(text,scope,spec,host_confirmed=True);plan,checks,summary,form=strict_plan(approved,text,scope)
  # All candidate/objective validation before ownership changes; original review behavior unchanged.
  epoch=self.epoch;until=self.deadline(epoch,30);self.cancel();self.scope=scope;self.until=until
  summary='Potwierdzone parametry przestrzenne. Nie jest to automatyczna interpretacja opisu.\n'+summary
  self.selection={'assembly':plan,'checks':checks,'form':form,'summary':summary,'reuse':{}}
  self.draft=self.seal('assembly-draft',c.digest([plan,checks,summary]));return self.draft,summary

class WorkshopSpatialReview075(AssemblyReview):
 """One existing Workshop owner for legacy and compact spatial plans. No assistant tool registration."""
 def _spatial(self,text,scope,spec,explicit,*,reuse=None,current=lambda:True):
  need(self.enabled and explicit is True and current() is True)
  approved=prepare(text,scope,spec,host_confirmed=True);plan,checks,summary,form=strict_plan(approved,text,scope)
  epoch=self.epoch;until=self.deadline(epoch,30);need(self.owned(epoch) and current() is True)
  self.cancel();self.scope=scope;self.until=until
  summary='Ręcznie potwierdzone parametry przestrzenne. Nie jest to automatyczna interpretacja opisu.\n'+summary
  self.selection={'assembly':plan,'checks':checks,'form':form,'summary':summary,'reuse':reuse or {},'spatial':{'goal':text,'spec':__import__('json').loads(approved.spec)}}
  self.draft=self.seal('assembly-draft',c.digest([plan,checks,summary]));return self.draft,summary
 def offer_spatial(self,text,scope,spec,*,explicit=False,current=lambda:True):return self._spatial(text,scope,spec,explicit,current=current)
 def select(self,token,scope,*,explicit=False,confirmed_idle=lambda:False,cancelled=lambda:False):
  selected=self.selection;epoch=self.epoch;meta=selected.get('spatial') if isinstance(selected,dict) and self.same(token,self.draft) else None
  result=super().select(token,scope,explicit=explicit,confirmed_idle=confirmed_idle,cancelled=cancelled)
  if meta is not None:
   need(self.owned(epoch) and self.same(self.review,result[0]) and self._assembly_current is not None)
   self._assembly_current['spatial']=meta
  return result
 def offer_revision(self,token,scope,name,material,pivot_cm,explicit=False):
  snapshot=self._assembly_current
  meta=snapshot.get('spatial') if isinstance(snapshot,dict) else None
  if meta is None:return super().offer_revision(token,scope,name,material,pivot_cm,explicit)
  need(self.same(token,self.review) and self.current(scope) and explicit is True and type(name)==str and (material is not None or pivot_cm is not None))
  import copy
  spec=copy.deepcopy(meta['spec']);parts=[x for x in spec['parts'] if x['id']==name];need(len(parts)==1)
  if material is not None:parts[0]['material']=copy.deepcopy(material)
  if pivot_cm is not None:parts[0]['pivot']=copy.deepcopy(pivot_cm)
  need(spec!=meta['spec']);epoch=self.epoch
  return self._spatial(meta['goal'],scope,spec,True,reuse=snapshot['receipts'],current=lambda:self.owned(epoch) and self._assembly_current is snapshot and self.same(token,self.review) and self.current(scope))
