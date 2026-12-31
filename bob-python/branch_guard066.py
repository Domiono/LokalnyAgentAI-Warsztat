"""One comparison and two return branches, bounded pure numeric subset."""
import re
NAME=r"[A-Za-z_][A-Za-z_0-9]{0,47}"
OPERAND=r"(?:"+NAME+r"|-?(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,9})?)"
COND=re.compile(r"([ \t]+)if[ \t]+("+OPERAND+r")[ \t]*(<=|>=|==|!=|<|>)[ \t]*("+OPERAND+r")[ \t]*:")
RET=re.compile(r"([ \t]+)return[ \t]+(.+)")
OPS=("<","<=",">",">=","==","!=")
def parse(rows):
    if len(rows) not in (4,5):return None
    c=COND.fullmatch(rows[1]);yes=RET.fullmatch(rows[2]);no=RET.fullmatch(rows[-1])
    if not c or not yes or not no:return None
    outer=c[1];inner=yes[1]
    if not inner.startswith(outer) or len(inner)<=len(outer) or len(set(outer+inner+no[1]))!=1:return None
    if len(rows)==4:
        if no[1]!=outer:return None
    else:
        if rows[3]!=outer+"else:" or no[1]!=inner:return None
    return c[2],c[3],c[4],yes[2],no[2]
def compare(a,op,b):
    if op=="<":return a<b
    if op=="<=":return a<=b
    if op==">":return a>b
    if op==">=":return a>=b
    if op=="==":return a==b
    if op=="!=":return a!=b
    raise ValueError("comparison")
def candidates(source):
    lines=source.splitlines(keepends=True)
    found=[(i,m) for i,row in enumerate(lines) if (m:=COND.fullmatch(row.rstrip("\r\n")))]
    if len(found)!=1:return []
    i,m=found[0];out=[]
    for op in OPS:
        if op==m[3]:continue
        row=lines[i];out.append("".join(lines[:i]+[row[:m.start(3)]+op+row[m.end(3):]]+lines[i+1:]))
    return out

def valid_tokens(tokens,params,gd):
    """Check all branch expressions structurally, including untested branches."""
    i=0
    def take(w):
        nonlocal i
        if i<len(tokens) and tokens[i]==w:i+=1;return True
        return False
    def atom(depth):
        nonlocal i
        if depth>16 or i>=len(tokens):return False
        if take("-"):return atom(depth+1)
        if take("("):return expr(depth+1) and take(")")
        token=tokens[i];i+=1
        if token in params:return True
        if token[0].isdigit():return not (len(token)>1 and token[0]=="0" and token[1]!=".")
        allowed={"maxi":2,"clampf":3} if gd else {"min":2,"max":2}
        if token not in allowed or not take("("):return False
        for k in range(allowed[token]):
            if k and not take(","):return False
            if not expr(depth+1):return False
        return take(")")
    def product(depth):
        if not atom(depth):return False
        while take("*") or take("/"):
            if not atom(depth):return False
        return True
    def expr(depth):
        if not product(depth):return False
        while take("+") or take("-"):
            if not product(depth):return False
        return True
    return bool(expr(0) and i==len(tokens))
