import grounded_evidence as e,grounded_math as m
q="ile za 2 doby, kaucja i 1 porcje proszku?";u="https://old.example.org/price"
row={"kind":"web","url":u,"excerpts":["Doba 24 PLN","Kaucja 77 PLN","Porcja proszku 12 PLN"]}
for extra in ({},{"page_body_indexes069":[]},{"page_body_indexes069":[0,1,1]},{"page_body_indexes069":[0,1,9]},{"body_indexes":[0,1,2]}):
 a={**row,**extra};assert not e.select_sources([a],q)
actual={**row,"page_body_indexes069":[0,1,2]}
assert "137 zł" in m.answer(e.select_sources([actual],q),q)
# A different origin remains outside the existing newest-origin boundary;
# an unbound current newer page cannot use a different publisher's capture.
foreign={**actual,"url":"https://other.example.net/price"}
assert e.select_sources([row,foreign],q)==[]
print("PASS 5 legacy/empty/malformed source controls; true bound body retained; different-origin scope unchanged.")
