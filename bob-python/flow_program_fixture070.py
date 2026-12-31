"""Synthetic approved graph for source/build/native QA."""
def n(id,label,lo="0",hi="1000000",integer=False):return {"id":id,"op":"number","label":label,"min":lo,"max":hi,"integer":integer}
def expr(id,expression):return {"id":id,"op":"formula","expression":expression}
def cmp(id,left,right,relation):return {"id":id,"op":"compare","left":left,"right":right,"relation":relation}
def select(id,condition,yes,no):return {"id":id,"op":"select","condition":condition,"yes":yes,"no":no}
def goal(title,nodes,outputs):return {"platform":"offline_browser","network":"none","title":title,"nodes":nodes,"outputs":[{"ref":ref,"label":label} for ref,label in outputs]}
TRIP=goal("Plan wydatków wyjazdu",[
 n("people","Osoby","1","100",True),n("food","Jedzenie na osobę","0","1000"),n("travel","Przejazd razem","0","10000"),n("reserve","Zapas","0","1000"),n("budget","Budżet","0","100000"),
 expr("meal","people * food"),expr("total","meal + travel + reserve"),expr("free","budget - total"),cmp("fits","budget","total","gte"),select("status","fits","W budżecie","Ponad budżet")],[("meal","Jedzenie"),("total","Razem"),("free","Pozostało"),("status","Ocena")])
