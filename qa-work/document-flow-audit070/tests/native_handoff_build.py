from pathlib import Path
import document_program070 as doc,document_graph070 as g
ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'artifacts/app5-native-source.zip').read_bytes();built=doc.build_archive(source)
apk,proof=doc.inspect_built(built,source);assert proof['permissions']==[] and proof['test_key_ephemeral']
(ROOT/'artifacts/app5-native-built.zip').write_bytes(built)
print('PASS native-generated source accepted by actual trusted local SDK: source',g.sha(source),'APK',g.sha(apk),'package',proof['package'],'permissions',proof['permissions'],'test signature',proof['test_key_ephemeral'])
