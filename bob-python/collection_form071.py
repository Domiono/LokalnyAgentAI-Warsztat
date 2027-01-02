"""Explicit typed fields, parameters and graph nodes, ordinary host form not arbitrary source."""
import collection_graph071 as g
import computed_record075 as computed
import re
OPS={'where':('field','parameter','relation'),'sort':('field','direction'),'columns':('fields',),'take':('limit',),'count':(),'sum':('field',)}
def manual(f):
    has_computed=type(f)is dict and 'computed' in f
    has_report=type(f)is dict and 'report' in f
    g.need(not (has_report and has_computed))
    expected=('profile','title','fields','parameters','operations','outputs')+(('computed',) if has_computed else ())+(('report',) if has_report else ())
    g.need(g.keys(f,*expected) and f['profile']=='collection')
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
    if has_computed:
        items=f['computed'];g.need(type(items)is list and 1<=len(items)<=4 and len(fields)+len(items)<=8)
        available={x['id'] for x in goal['fields'] if x['type']=='liczba'};goal['computed']=[]
        for j,item in enumerate(items,1):
            g.need(g.keys(item,'label','tokens'));formula=tokens_formula(item['tokens'],available);cid='c'+str(j)
            goal['computed'].append({'id':cid,'label':item['label'],'formula':formula});available.add(cid)
        computed.compile_goal(goal)
    else:g.compile_goal(goal)
    if has_report:
        import collection_report079 as printable
        wrapped={'platform':'android_records_report','collection':goal,'report':f['report']}
        printable.compile_goal(wrapped);return wrapped
    return goal
def tokens_formula(tokens,available):
    g.need(type(tokens)is list and 3<=len(tokens)<=31)
    result=[]
    for t in tokens:
        g.need(g.keys(t,'kind','value') and type(t['kind'])is str and type(t['value'])is str);k,v=t['kind'],t['value']
        if k=='field':g.need(v in available)
        elif k=='literal':g.need(re.fullmatch(r'[0-9]{1,8}(?:[.,][0-9]{1,6})?',v) is not None)
        elif k=='operator':g.need(v in ('+','-','*','/'))
        elif k=='brace':g.need(v in ('(',')'))
        else:raise ValueError('Niepotwierdzony element wzoru.')
        result.append(v)
    return ' '.join(result)
def preview(goal):
    if type(goal)is dict and goal.get('platform')=='android_records_report':
        import collection_report079 as printable
        return printable.preview(goal)
    return computed.preview(goal) if type(goal)is dict and 'computed' in goal else g.preview(goal)
