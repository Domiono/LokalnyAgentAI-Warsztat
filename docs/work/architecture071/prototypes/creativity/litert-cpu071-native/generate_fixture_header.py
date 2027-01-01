#!/usr/bin/env python3
import hashlib,pathlib,sys
from build_arithmetic import make
from verify_arithmetic import verify
p=pathlib.Path(sys.argv[1]);data=make();verify(data)
assert len(data)==484 and hashlib.sha256(data).hexdigest()=='153f5d61bb91e1fc4753f2252a7b3f91054074506628e9199723187678d3b8ad'
p.write_text('#pragma once\nstatic constexpr unsigned char kFixtureBytes[] = {'+','.join(str(v) for v in data)+'};\n')
