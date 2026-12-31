"""Classify exact GitHub result metadata before bounded, read-only download."""
from artifact_photo import MAX_ZIP
import re
MAX_ATTEMPTS=6

def selection067(rows):
    if not isinstance(rows,list):return 'retry',None
    if not rows:return 'retry',None # GitHub can publish artifacts just after completion.
    candidates=[]
    for row in rows:
        if not isinstance(row,dict):continue
        name=row.get('name');kind='photo' if name in ('ai-image','realistic-image') else 'model' if name=='blender-model' else None
        if not kind or row.get('expired'):continue
        size=row.get('size_bytes');rid=str(row.get('id',''))
        if type(size) is int and 0<size<=MAX_ZIP and re.fullmatch(r'[1-9][0-9]{0,20}',rid):candidates.append((kind,rid))
    if len(candidates)==1:return candidates[0]
    return 'fallback',None # unknown, expired, oversize or ambiguous: do not download.

def classify(rows):
    return selection067(rows)[0]
