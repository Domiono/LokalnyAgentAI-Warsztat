"""Price research preserves complete bounded actual passages, not 22-word slices.
Local arithmetic must not discard price qualifications or alternate plans.
"""
import re
from natural_chat import fold
import research_audit059 as audit,research_pair062 as pair,research_numbers066 as numbers,research_price_total064 as total
PRICE_CUE=re.compile(r"\b(?:price|pricing|cost|cena|ceny|koszt|plan|subscription|abonament|oplat\w*)\b",re.I)
def select(row,topic,aliases):
    body=audit.passages(row);keys=pair.words(topic);required=numbers.constraints(topic)
    quotes=[];uncertain=False
    for v in body:
        words=pair.words(v)
        match=keys<=words and numbers.permits(v,required)
        criterion=any(pair.words(alias)<=words for alias in aliases)
        if match and (criterion or total.CURRENCY.search(fold(v))):
            if v not in quotes:quotes.append(v)
            # Chunks are limited to ~340 chars by the existing body reader.
            # Do not compute from a likely split segment or an open clause.
            if len(v)>=300 or not re.search(r"[^.]\.$|[!?]$",v):uncertain=True
        elif total.AMBIGUOUS.search(fold(v)) and (criterion or PRICE_CUE.search(fold(v)) or total.CURRENCY.search(fold(v))):
            # A separate visible price caveat cannot be safely assigned to
            # one plan; do not silently ignore it or invent a relationship.
            uncertain=True
    return quotes[:3],uncertain or len(quotes)>3 or len(body)>=32
