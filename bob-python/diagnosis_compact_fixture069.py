"""Large benign generated code inventory with verified import/call dependency."""
TASK="Rabat nie dziala"
def files():
 # Many irrelevant syntactically valid rows, unique identifiers; no model.
 fs={f'module_{k:02}.py': ''.join(f'var_{i:04}_value = {i}+{k}\n' for i in range(400)) for k in range(80)}
 fs.update({
 'main.py': 'from core import discount\n'+''.join(f'local_{i:04}_value = {i}\n' for i in range(300))+'result = discount(100, 10)\n',
 'core.py':'def discount(price, total):\n return price - total\n',
 'shadow.py':'from shadowed import discount\ndiscount = alternate\nresult = discount(20,1)\n',
 'shadowed.py':'def discount(price, total):\n return price\n',
 'dup.py':'from duplicate import discount\nfrom duplicate2 import discount\nresult = discount(5,1)\n',
 'duplicate.py':'def discount(price,total):\n return price\n',
 'duplicate2.py':'def discount(price,total):\n return total\n',
 'quoted.py':'note = """from quoted_target import discount\nresult = discount(9,1)\n"""\n',
 'quoted_target.py':'def discount(price,total):\n return total\n',
 'game.gd':'const Logic = preload("res://logic.gd")\nfunc trigger():\n    return Logic.discount(9,1)\n',
 'logic.gd':'func discount(price,total):\n    return price - total\n',
 'shadow_gd.gd':'const Logic = preload("res://ignored.gd")\nvar Logic = Other\nfunc trigger():\n    return Logic.discount(9,1)\n',
 'ignored.gd':'func discount(price,total):\n return total\n',
 })
 return fs
if __name__=='__main__':
 import sys
 from pathlib import Path
 p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
 for n,b in files().items():(p/n).write_bytes(b.encode())
