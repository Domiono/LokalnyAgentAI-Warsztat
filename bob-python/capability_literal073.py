"""Conservative typo resolution of an explicit format literal in a complete
existing typed app grammar. No correction of paths, commands or free prose."""
import re
# Include neighboring unsupported formats so a known extension is never
# reinterpreted as a supported one. No meaning is inferred from edit distance.
FORMATS=frozenset('docx doc docm dot dotx dotm odt ott rtf txt pdf xps oxps epub html htm xml json csv tsv xls xlsx xlsm xltx ppt pptx pptm potx odp ods pages numbers key zip 7z gz tar'.split())
TOKEN=re.compile(r'(?<!\S)\.?[a-z0-9]{3,8}(?!\S)')
def transposed(word,vocabulary):
    if word in vocabulary:return None
    options={word[:i]+word[i+1]+word[i]+word[i+2:] for i in range(len(word)-1) if word[i]!=word[i+1]}
    hits=options&set(vocabulary)
    return next(iter(hits)) if len(hits)==1 else None
def resolve(body,matchers,allowed,vocabulary=FORMATS):
    """One exact token and unique same-length adjacent swap, only if entire
    normalized body is already accepted by an existing typed capability.
    No insertion/deletion/substitution, no unknown format ambiguity guessing."""
    if not isinstance(body,str) or len(body)>400:return body
    if any(p.fullmatch(body) for p in matchers):return body
    accepted=set()
    for m in TOKEN.finditer(body):
        raw=m[0];dot=raw.startswith('.');word=raw[1:] if dot else raw
        hit=transposed(word,vocabulary)
        if hit not in allowed:continue
        candidate=body[:m.start()]+('.' if dot else '')+hit+body[m.end():]
        if any(p.fullmatch(candidate) for p in matchers):accepted.add(candidate)
    return next(iter(accepted)) if len(accepted)==1 else body
