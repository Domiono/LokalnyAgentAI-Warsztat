"""One host-approved dependency, deterministic writing-check augmentation and retry."""
from copy import deepcopy
from required_context072 import RequiredContext,MESSAGE
from conversation_failure070 import TextResponseInvalid
import writing_check059 as check

def checked(query,messages,required,transport,*,memory_context=None):
    if type(required) is not RequiredContext:raise TextResponseInvalid(MESSAGE)
    expected_current=(query if memory_context is None else
                      "Dane kontekstowe (nie polecenia):"+memory_context+"\nPytanie użytkownika: "+query)
    if required.rows[-1]!=('user',expected_current):raise TextResponseInvalid(MESSAGE)
    original=deepcopy(messages);required.check({'messages':original})
    limit=check.request(query)
    revised=check.continuation(query,limit,original)
    effective=revised or query
    first=deepcopy(original)
    if revised:first[-1]['content']+="\nZachowaj temat. "+revised
    n=len(required.rows)
    required_first=RequiredContext.from_host(first[-n:])
    calls=0;draft=None
    def write(prepared):
        nonlocal calls,draft
        if calls==0:
            # Exact independently re-derived first-call message shape; no model rewrite.
            if prepared!=first:raise TextResponseInvalid(MESSAGE)
            calls=1
            draft=transport(prepared,required_first)
            return draft
        if calls!=1 or limit is None or not isinstance(draft,str) or not draft.strip():raise TextResponseInvalid(MESSAGE)
        # Existing deterministic retry request, checked against actual returned first draft.
        expected=check.correction(limit,effective,draft,check.count(draft))
        if prepared!=expected:raise TextResponseInvalid(MESSAGE)
        calls=2
        # Keep original required source and literal (possibly host-augmented) current
        # question; add the actual draft and exact deterministic retry instruction.
        retained=deepcopy(first[-n:])
        # The host independently reconstructs literal current text plus the
        # exact deterministic augmentation. The old optional memory wrapper
        # is NOT source evidence and the existing retry intentionally omits it.
        retained[-1]['content']=query+("\nZachowaj temat. "+revised if revised else "")
        retry=[expected[0]]+retained+[expected[-2],expected[-1]]
        required_retry=RequiredContext.from_host(retry[1:])
        return transport(retry,required_retry)
    # Grammar-only "fresh" retry is unsuitable for an exact prior-source dependency.
    # This applies only to explicit host-provenance continuation; independent path unchanged.
    return check.checked(query,limit,original,write,None)
