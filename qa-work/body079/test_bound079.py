import page_evidence as p,copy
u='https://cedar-catalog.example.org/pump';q='wydajnosc pompy Cedr';m='Wydajnosc pompy Cedr 99 litry'
legacy={'kind':'web','url':u,'excerpts':[m]}
assert p._bound_rows(legacy) is None
old=p.result(legacy,q)
assert m in old and p.LEGACY_NOTE in old and 'cytaty ze strony' not in old
assert p.LEGACY_NOTE in p.history_search([legacy],q)[0]
for invalid in [[],[1],[0,0],[True],[0.0],None]:
 row={**legacy,'page_body_indexes069':invalid};assert p._bound_rows(row)==[] and m not in p.result(row,q) and not p.history_search([row],q)[1]
for invalid in [{'citation_indexes':[0],'body_indexes':[1]},{'body_indexes':[0]},{'citation_indexes':[0],'page_body_indexes069':[0]}]:
 row={**legacy,**invalid};assert p._bound_rows(row)==[] and m not in p.result(row,q) and not p.history_search([row],q)[1]
print('PASS 9 modern malformed/empty controls, legacy unindexed explicitly disclosed')
