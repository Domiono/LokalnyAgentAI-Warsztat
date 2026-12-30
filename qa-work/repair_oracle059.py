"""Verify proposed arithmetic edits against unseen inputs in CPython and Godot.

Only the fixed functions below are ever run. Never read or execute a user project.
"""
import argparse
import base64
import itertools
from pathlib import Path
from expression_oracle import python_results, godot_results
from function_probe059 import Function
import example_memory059 as memory
import example_repair059 as repair

PAIRS=[
    ("x + y + 7","x * y + 7"),
    ("x - y + 11","x + y + 11"),
    ("x * y - 6","x * y + 6"),
    ("x - y - 2","x * y - 2"),
    ("x + y * 3","(x + y) * 3"),
    ("x - y * 5","(x - y) * 5"),
    ("9 * x - y","9 * (x - y)"),
    ("x * 3 + y","x * (3 + y)"),
]
# Reserve the first four, all other pairs are hidden from the repair engine.
TRAIN=[(2,3),(4,5),(0,4),(-1,4)]
GRID=list(itertools.product(range(-18,19),repeat=2))
HOLDOUT=[point for point in GRID if point not in TRAIN]
PROJECT="b"*64

def encoded(source):
    return base64.b64encode(source.encode("ascii")).decode("ascii")


def generate(args):
    with args.out.open("x",encoding="ascii",newline="\n") as out:
        for lang in ("py","gd"):
            path="functions."+lang
            start="def" if lang=="py" else "func"
            block=[f"{start} fixture_{n}(x: int, y: int) -> int:\n    return {new}\n"
                   for n,(_,new) in enumerate(PAIRS)]
            samples=TRAIN+HOLDOUT
            truths=python_results(block,samples) if lang=="py" else godot_results(block,samples,args.godot)
            for i,(ref,new) in enumerate(zip(truths,block,strict=True)):
                target=("extends RefCounted\n" if lang=="gd" else "")+new
                before=target.replace(PAIRS[i][1],PAIRS[i][0])
                tests=[(x,y,ref[j]) for j,(x,y) in enumerate(TRAIN)]
                raw=memory.apply("{}",PROJECT,"save",path,tests,before)[1]
                result,proposal=repair.plan(raw,PROJECT,path,before)
                assert proposal==target,(lang,i,result,proposal)
                fn=Function(proposal,lang=="gd")
                row=[lang,encoded(before),encoded(target)]
                for (x,y),value in zip(samples,ref,strict=True):
                    assert fn.call((x,y))==value
                    row.append(f"{x},{y},{value}")
                print(*row,sep="\t",file=out)
            print("PASS",lang,len(block),"exact proposals,",len(block)*len(HOLDOUT),
                  "independent outcomes from the native runtime",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--godot",default="godot")
    parser.add_argument("--out",type=Path,required=True)
    generate(parser.parse_args())
