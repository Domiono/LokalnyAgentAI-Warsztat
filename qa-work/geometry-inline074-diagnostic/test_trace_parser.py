import ast,re
from pathlib import Path
p=Path(__file__).parent/'android_inline_positive074.py';tree=ast.parse(p.read_text());n=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='parse_geometry_logs');g={'re':re};exec(compile(ast.Module(body=[n],type_ignores=[]),'trace','exec'),g);parse=g['parse_geometry_logs']
s='I/BobGeometry074( 123): G074_1_host_ram_mib_1400_300_0\nI/BobGeometry070( 123): HOST_receipt_hash_verified\nI/OtherApp( 123): G074_9_fake\nI/BobGeometry074( 123): G074_3_stage secret text\nI/BobGeometry074( 123): G074_2_host_admission_1\n'
assert parse(s)==['G074_1_host_ram_mib_1400_300_0','HOST_receipt_hash_verified','G074_2_host_admission_1']
try:parse('I/BobGeometry074( 123): G074_1_stage\n'*1501)
except AssertionError:pass
else:raise AssertionError('unbounded trace accepted')
print('PASS bounded exact log tags, arbitrary tag/free text omitted, overflow HOLD; no native claim')
