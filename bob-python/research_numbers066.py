"""Keep exact requested versions, quantities and ISO dates in live evidence.
The existing local_words tokenizer preserves quantities/signs/decimal versions;
ISO dates additionally retain order. No inferred unit conversion or dates.
"""
import re,web_terms059
_DATE=re.compile(r'(?<![\w-])\d{4}-\d{2}-\d{2}(?![\w-])')
def constraints(query):
 return {x for x in web_terms059.local_words(query,query=True) if any(c.isdigit() for c in x)},set(_DATE.findall(query))
def permits(text,required):
 words,dates=required
 return words<=web_terms059.local_words(text) and dates<=set(_DATE.findall(text))
