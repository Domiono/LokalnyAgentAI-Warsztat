"""Independent expected values from CPython and headless Godot, synthetic samples only.

Usage: python qa-work/expression_oracle.py --godot godot --out path/to/new.tsv
To check the Java port, supply that TSV to pl.localagent.ai.ProbeExpression059.
Never opens or executes a user's project or reads input from a project file.
"""
import argparse
import base64
import itertools
from pathlib import Path
import random
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from function_probe059 import Function


def expression(rng,depth,lang,integer):
    if depth==0:
        return rng.choice(["x","y","1","2","3","7","11"] if integer else ["x","y","0.25","2.0","1.5","3","-1.25"])
    op=rng.choice(["+","-","*","/","/","mixed","bracket","fn"])
    left=expression(rng,depth-1,lang,integer)
    if op=="/":
        return f"({left}) / "+rng.choice(["2","3","7","11"])
    if op=="bracket":
        return "-("+left+")"
    right=expression(rng,depth-1,lang,integer)
    if op=="fn":
        if lang=="py":
            return f"max({left}, {right})"
        if integer:
            return f"maxi({left}, {right})"
        return f"clampf({left}, -3.0, 3.0)"
    if op=="mixed":
        return f"{left} + {right} / 2"
    return f"({left}) {op} ({right})"


def functions(rng,lang,integer,count):
    typ="int" if integer else "float"
    label="func" if lang=="gd" else "def"
    wrappers=["x + y / 2","(x + y) / 2","x - y","x * (1 - y)"]
    if integer:
        wrappers.append("maxi(0, x - y)" if lang=="gd" else "max(0, x - y)")
    else:
        wrappers.extend(["(x + y) / 2.0","x * (1.0 - y / 100.0)",
            "clampf(x, 0.0, 1.0)" if lang=="gd" else "max(0.0, min(1.0, x))"])
    while len(wrappers)<count:
        s=expression(rng,3,lang,integer)
        if s not in wrappers and len(s)<=340:
            wrappers.append(s)
    return [f"{label} fixture_{n}(x: {typ}, y: {typ}) -> {typ}:\n    return {s}\n"
            for n,s in enumerate(wrappers)]


def values(integer):
    samples=[-17,-8,-3,-1,0,1,2,7,18] if integer else [-17.125,-6.5,-1.75,-.125,0.,.75,1.25,4.125,11.]
    return list(itertools.product(samples,repeat=2))


def python_results(block,samples):
    # Source strings are generated only by the fixed grammar above.
    table={}
    for index,fn in enumerate(block):
        exec(compile(fn,"synthetic.py","exec"),table)
        test=table["fixture_"+str(index)]
        yield [test(x,y) for x,y in samples]


def godot_results(block,samples,exe):
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        (folder/"project.godot").write_text('config_version=5\n[application]\nconfig/name="Numeric QA"\n')
        body="extends SceneTree\n\n"+"\n".join(block)
        body+="\nfunc _initialize():\n    var rows = "+str([list(p) for p in samples])+"\n"
        body+='    var out = FileAccess.open("res://out.txt", FileAccess.WRITE)\n'
        for i in range(len(block)):
            body+='    for v in rows:\n        out.store_line("%.15f" % float(fixture_'+str(i)+'(v[0], v[1])))\n'
        body+="    out.close()\n    quit()\n"
        (folder/"suite.gd").write_text(body)
        run=subprocess.run([exe,"--headless","--path",td,"--script","res://suite.gd"],cwd=td,
                           capture_output=True,text=True,timeout=100)
        if run.returncode!=0 or "SCRIPT ERROR" in run.stderr:
            raise RuntimeError(run.stderr[:1400])
        lines=(folder/"out.txt").read_text().splitlines()
        assert len(lines)==len(samples)*len(block)
        for i in range(0,len(lines),len(samples)):
            yield [float(v) for v in lines[i:i+len(samples)]]


def generate(args):
    with args.out.open("x",encoding="ascii",newline="\n") as out:
        for lang,integer in itertools.product(["py","gd"],[False,True]):
            rng=random.Random(274+int(integer))
            samples=values(integer)
            checked=0
            block=functions(rng,lang,integer,args.count)
            values_for_source=python_results(block,samples) if lang=="py" else godot_results(block,samples,args.godot)
            for src,ref in zip(block,values_for_source,strict=True):
                source=("extends RefCounted\n" if lang=="gd" else "")+src
                tool=Function(source,lang=="gd")
                row=[lang,base64.b64encode(source.encode()).decode()]
                for (x,y),expected in zip(samples,ref,strict=True):
                    actual=tool.call((x,y))
                    assert abs(actual-expected)<=1e-8,(src,x,y,actual,expected)
                    row.append(f"{x},{y},{expected}")
                    checked+=1
                print(*row,sep="\t",file=out)
            print("PASS",lang,"integers" if integer else "floats",checked,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--godot",default="godot")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--count",type=int,default=128,choices=range(8,513),metavar="8..512")
    generate(p.parse_args())
