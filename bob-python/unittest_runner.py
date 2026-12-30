"""Trusted helper executed INSIDE a disposable project sandbox, not on host user code."""
import os,sys,unittest
from pathlib import Path
if len(sys.argv)!=3:raise SystemExit(2)
project=Path(sys.argv[1]).resolve(strict=True)
start=sys.argv[2]
if start not in (".","tests"):raise SystemExit(2)
folder=(project/start).resolve(strict=True)
if not project.is_dir() or not folder.is_dir() or not folder.is_relative_to(project):raise SystemExit(2)
os.chdir(project);sys.path.insert(0,str(project));sys.dont_write_bytecode=True
suite=unittest.defaultTestLoader.discover(start_dir=str(folder),pattern="test_*.py")
result=unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(0 if result.wasSuccessful() and result.testsRun>0 else 1)
