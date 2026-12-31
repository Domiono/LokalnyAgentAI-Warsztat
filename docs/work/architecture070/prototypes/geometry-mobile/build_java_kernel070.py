"""Generate Android-package name for exact already-tested pure JVM geometry validator."""
from pathlib import Path
import hashlib
p=Path(__file__).parent;src=(p.parent/'geometry/GeometryHost070.java').read_bytes()
assert hashlib.sha256(src).hexdigest()=='cea50cad2a9d748488766b6eea536a85a21c333c6c89446feb858bdfe4222ccc'
# Android bootclasspath stub has no lambda metafactory; replace only two
# Map.computeIfAbsent lambdas with equivalent explicit get/put operations.
text=src.decode()
old='static void link(Map<Integer,Set<Integer>> m,int a,int b){m.computeIfAbsent(a,x->new HashSet<>()).add(b);m.computeIfAbsent(b,x->new HashSet<>()).add(a);}'
new='static void link(Map<Integer,Set<Integer>> m,int a,int b){Set<Integer> x=m.get(a),y=m.get(b);if(x==null){x=new HashSet<>();m.put(a,x);}if(y==null){y=new HashSet<>();m.put(b,y);}x.add(b);y.add(a);}'
assert text.count(old)==1;text=text.replace(old,new)
old='link(fans.computeIfAbsent(x,k->new HashMap<>()),y,z);'
new='Map<Integer,Set<Integer>> fan=fans.get(x);if(fan==null){fan=new HashMap<>();fans.put(x,fan);}link(fan,y,z);'
assert text.count(old)==1;text=text.replace(old,new)
(p/'scratch/GeometryHost070.java').write_text('package pl.localagent.ai;\n'+text)
