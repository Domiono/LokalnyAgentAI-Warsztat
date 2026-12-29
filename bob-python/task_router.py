"""Model proposes one allowlisted tool; host opens the appropriate review flow."""
import json,os
ROUTES=("programming","model3d","material","image","analysis","unclear")
LABELS={"programming":"Programowanie","model3d":"Blender – model 3D","material":"Materiały PBR","image":"SD-Turbo – obraz","analysis":"Analiza projektu","unclear":"Doprecyzuj zadanie"}
REASONS={"programming":"Zmiana kodu projektu.","model3d":"Recepta prostego rekwizytu 3D.","material":"Cztery mapy materiału do gry.","image":"Zadanie generatora obrazów, opis można poprawić.","analysis":"Odczyt i analiza projektu bez zapisu.","unclear":"Potrzebny dokładniejszy opis."}
def schema():
    return {"type":"object","properties":{"tool":{"type":"string","enum":list(ROUTES)}},"required":["tool"],"additionalProperties":False}
def validate(result,task):
    if not isinstance(result,dict) or set(result)!={"tool"} or result.get("tool") not in ROUTES:raise ValueError("Nieprawidłowa klasyfikacja.")
    tool=result["tool"];return {"tool":tool,"label":LABELS[tool],"prompt":task,"reason":REASONS[tool]}
def route(model,task):
    from agent import request_json
    if not isinstance(task,str) or not 2<=len(task)<=1200:raise ValueError("Wpisz zadanie 2–1200 znaków.")
    system="Klasyfikuj zadanie bez wykonywania. Zwróć dokładnie {tool}. programming=naprawa/tworzenie kodu, w tym kod dotyczący tekstur; model3d=stwórz fizyczny model, prosty rekwizyt; material=stwórz teksturę PBR/powtarzalną powierzchnię; image=wygeneruj obraz/zdjęcie/ilustrację; analysis=odczyt/analiza projektu bez zmiany; unclear=brak danych. Nie dopisuj żadnego tekstu."
    key=os.environ.get("LOCAL_AGENT_API_KEY");headers={"Authorization":"Bearer "+key} if key else None
    r=request_json(model.url,{"model":model.model,"messages":[{"role":"system","content":system},{"role":"user","content":task}],"temperature":0.0,"max_tokens":40,"response_format":{"type":"json_object","schema":schema()}},headers=headers,timeout=120)
    return validate(json.loads(r["choices"][0]["message"]["content"]),task)
