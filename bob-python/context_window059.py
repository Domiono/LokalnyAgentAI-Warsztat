"""Fit whole turns to a managed llama.cpp context without cutting the last request."""
import http.client
import json

LIMIT_MESSAGE=("Ta wiadomość z instrukcjami przekracza okno lokalnego modelu. "
               "Podziel tekst na części. Nie wysłałem uciętego polecenia.")
COUNT_MESSAGE=("Nie udało mi się sprawdzić długości rozmowy w lokalnym silniku. "
               "Skróć tekst albo ponownie uruchom model. Nie wysłałem uciętego polecenia.")


def send_aux(port,key,path,payload):
    # The port was allocated by ManagedEngine. No system proxy, redirects or user-selected addresses.
    if not isinstance(port,int) or not 1024<=port<=65535 or not key or path not in ("/apply-template","/tokenize"):
        raise ValueError("unavailable tokenizer")
    connection=http.client.HTTPConnection("127.0.0.1",port,timeout=4)
    try:
        connection.request("POST",path,body=json.dumps(payload,ensure_ascii=False).encode(),
                           headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
        response=connection.getresponse()
        if response.status!=200:
            raise ValueError("tokenizer status")
        raw=response.read(524289)
        if len(raw)>524288:
            raise ValueError("tokenizer output")
        return json.loads(raw)
    finally:
        connection.close()


def tokens(port,key,body):
    template=send_aux(port,key,"/apply-template",body)
    if not isinstance(template,dict) or not isinstance(template.get("prompt"),str) or not template["prompt"]:
        raise ValueError("template")
    result=send_aux(port,key,"/tokenize",{"content":template["prompt"],"parse_special":True,"add_special":True})
    ids=result.get("tokens") if isinstance(result,dict) else None
    if not isinstance(ids,list) or not ids or not all(type(x) is int for x in ids):
        raise ValueError("tokens")
    return len(ids)


def fit(body,capacity,counter):
    rows=body["messages"]
    if not rows or rows[-1]["role"]!="user" or not rows[-1]["content"] or not 1024<=capacity<=32768:
        raise ValueError(LIMIT_MESSAGE)
    system=rows[:1] if rows[0]["role"]=="system" else []
    starts=[i for i,row in enumerate(rows) if row["role"]=="user"]
    desired=min(body["max_tokens"],capacity-160)
    reserve=48
    failed=False
    candidate=None
    for start in starts:
        chosen=system+rows[start:]
        # For small inputs one UTF-8 byte per token is a conservative estimate plus framing.
        bound=sum(len(row["content"].encode("utf-8"))+48 for row in chosen)+160
        request={**body,"messages":chosen}
        if bound+desired+reserve<=capacity:
            return request
        n=bound
        if not failed:
            try:
                n=counter(request)
                if type(n) is not int or n<1:
                    raise ValueError("bad count")
            except (ValueError,OSError,http.client.HTTPException,RecursionError,TypeError):
                failed=True
                n=bound
        room=capacity-n-reserve
        if room>=desired:
            return request
        # Keep a complete recent exchange if it still leaves a useful answer window.
        if room>=min(desired,256):
            return {**request,"max_tokens":room}
        if start==starts[-1] and room>=min(96,desired):
            candidate={**request,"max_tokens":room}
    if not candidate:
        raise ValueError(COUNT_MESSAGE if failed else LIMIT_MESSAGE)
    return candidate
