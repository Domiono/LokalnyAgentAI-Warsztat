"""Explicit typed fields, parameters and graph nodes, ordinary host form not arbitrary source."""
import collection_graph071 as g
OPS={'where':('field','parameter','relation'),'sort':('field','direction'),'columns':('fields',),'take':('limit',),'count':(),'sum':('field',)}
def manual(f):
    g.need(g.keys(f,'profile','title','fields','parameters','operations','outputs') and f['profile']=='collection')
    fields=f['fields'];pars=f['parameters'];ops=f['operations'];outs=f['outputs']
    g.need(type(fields)is list and 1<=len(fields)<=8 and type(pars)is list and len(pars)<=6 and type(ops)is list and 1<=len(ops)<=12 and type(outs)is list and 1<=len(outs)<=6)
    def typed(a,p):
        g.need(all(g.keys(x,'label','type') for x in a))
        return [dict(x,id=p+str(j)) for j,x in enumerate(a,1)]
    ns=[]
    for j,x in enumerate(ops,1):
        g.need(type(x)is dict and type(x.get('op'))is str and x['op'] in OPS and g.keys(x,'op','input',*OPS[x['op']]))
        ns.append(dict(x,id='r'+str(j)))
    goal={'platform':'android_records','network':'none','title':f['title'],'fields':typed(fields,'f'),'parameters':typed(pars,'p'),'nodes':ns,'outputs':outs}
    g.compile_goal(goal);return goal
preview=g.preview
