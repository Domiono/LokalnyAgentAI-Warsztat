"""Pure verifier of exact synthetic Android Java-only proof and visible UI."""
import re,xml.etree.ElementTree as ET
PACKAGE="pl.bob.proofharnessqa071"
CASE="proof-harness071-java-v1"
def need(ok,msg):
 if not ok:raise ValueError(msg)
def verify(proof,legacy,uid,pid,xml,events):
 need(type(proof) is bytes and 1<=len(proof)<=512 and proof==legacy,"proof bytes mismatch")
 need(type(uid) is int and uid>=10000 and type(pid) is int and pid>0,"owner")
 expected=(f"case={CASE}\nuid={uid}\npid={pid}\napi=35\nabi=x86_64\ndebuggable=true\nowner_match=true\natomic_mode=0600\nPASS Java-only Activity proof transport; no native child or model\n").encode()
 need(proof==expected,"exact app-generated proof")
 need(type(xml) is bytes and len(xml)<=65536 and b'<!' not in xml,"UI bytes")
 root=ET.fromstring(xml);hits=[e for e in root.iter('node') if e.attrib.get('package')==PACKAGE and e.attrib.get('text')==f'PASS Bob proof harness uid={uid} pid={pid}']
 need(len(hits)==1,"actual visible same owner PASS")
 need(type(events) is str and len(events)<=65536,"diagnostic logs")
 # All app-tag events are tied to the same actual PID/UID, in order.
 needles=[f"activity_enter uid={uid} pid={pid}",f"published_no_backup uid={uid} pid={pid}",f"published_legacy_files uid={uid} pid={pid}",f"visible_pass uid={uid} pid={pid}"]
 lines=events.splitlines();pos=-1
 for n in needles:
  match=[i for i,l in enumerate(lines) if l.endswith(n) and re.search(r'^\d\d-\d\d\s+\d\d:\d\d:\d\d\.\d+\s+'+str(pid)+r'\s+\d+\s+[IWE]\s+BobProofHarness071\s*:',l)]
  need(len(match)==1 and match[0]>pos,"missing/duplicate/out-of-order app stage");pos=match[0]
 need('HOLD Bob proof harness' not in events,"app HOLD")
 return True
