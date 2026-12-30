"""Explicit fact-check of the immediate public topic, never prior assistant text."""
import re
import research
import research_follow054
import source_switch058
import web_search

def requested(text):
    return isinstance(text,str) and len(text)<=120 and bool(re.fullmatch(
        r"(?:(?:prosze|to|teraz)[ ,:]+)*(?:sprawdz|zweryfikuj)(?: (?:to|te informacje|jeszcze raz))? (?:w internecie|w sieci)[.!?]*",
        web_search.fold(text)))

def plan(anchor, prior):
    # A direct URL/domain stays in the already implemented exact-page route.
    # No automatic expansion of a user-constrained domain or direct pair.
    if isinstance(anchor,dict):
        kind=anchor.get("kind")
        if kind=="web":
            return ("page",None)
        if kind=="search":
            if source_switch058.query(anchor) is None:
                return ("hold",None)
            saved=research_follow054.saved(anchor)
            return ("saved",saved) if saved else ("hold",None)
        if kind=="research":
            if "research_site" in anchor or "research_direct" in anchor or anchor.get("research_provider061","web")!="web":
                return ("hold",None)
            q=source_switch058.query(anchor)
            if q is None:
                return ("hold",None)
            return ("fresh",q)
        return ("hold",None)
    if not isinstance(prior,str):return ("hold",None)
    import public_web
    if public_web.domain(prior) and public_web.wants_web(prior)=="read":
        return ("page",None)
    q=research.query(prior)
    # The user explicitly asks for online verification, but only pass an
    # already recognizable public question. Refuse personal context and paths.
    if q is None or research.explicit_read_query("Przeszukaj internet "+q) in (None,""):
        return ("hold",None)
    return ("fresh",q)
