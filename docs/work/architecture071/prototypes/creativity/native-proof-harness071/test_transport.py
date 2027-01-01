import unittest,ast,pathlib,subprocess
from verify_transport import verify,PACKAGE,CASE
D=pathlib.Path(__file__).parent
UID,PID=10123,1234
PROOF=(f"case={CASE}\nuid={UID}\npid={PID}\napi=35\nabi=x86_64\ndebuggable=true\nowner_match=true\natomic_mode=0600\nPASS Java-only Activity proof transport; no native child or model\n").encode()
XML=f'<hierarchy><node package="{PACKAGE}" text="PASS Bob proof harness uid={UID} pid={PID}"/></hierarchy>'.encode()
EVENTS='\n'.join(f'01-01 03:00:00.001 {PID} 1300 I BobProofHarness071: {a} uid={UID} pid={PID}' for a in ['activity_enter','published_no_backup','published_legacy_files','visible_pass'])
class Proof(unittest.TestCase):
 def test_expected(self):self.assertTrue(verify(PROOF,PROOF,UID,PID,XML,EVENTS))
 def test_wrong_bytes(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF+b'\n',UID,PID,XML,EVENTS)
 def test_own_uid(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF,UID+1,PID,XML,EVENTS)
 def test_wrong_pid(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF,UID,PID+1,XML,EVENTS)
 def test_missing_ui(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF,UID,PID,b'<hierarchy/>',EVENTS)
 def test_other_package(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF,UID,PID,XML.replace(PACKAGE.encode(),b'pl.other'),EVENTS)
 def test_fake_log_tag(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF,UID,PID,XML,EVENTS.replace('BobProofHarness071','Other'))
 def test_wrong_log_pid(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF,UID,PID,XML,EVENTS.replace(f" {PID} 1300 I",f" {PID+1} 1300 I"))
 def test_duplicate_log(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF,UID,PID,XML,EVENTS+'\n'+EVENTS)
 def test_reordered_log(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF,UID,PID,XML,'\n'.join(reversed(EVENTS.splitlines())))
 def test_failed_stage(self):
  with self.assertRaises(ValueError):verify(PROOF,PROOF,UID,PID,XML,EVENTS+'\nHOLD Bob proof harness stage=legacy_files')
 def test_malformed_xml(self):
  with self.assertRaises(Exception):verify(PROOF,PROOF,UID,PID,b'<!DOCTYPE test><hierarchy/>',EVENTS)
 def test_guard_source(self):
  s=(D/'native_transport.py').read_text();ast.parse(s);self.assertLess(s.index('run_as_id_early'),s.index('activity_start'));self.assertNotIn("'logcat','-c'",s);self.assertNotIn('2>/dev/null',s);self.assertIn("runas('/system/bin/cat'",s);self.assertIn('legacy_bare_test',s);self.assertIn('cleanup_uninstall',s)
  shell=(D/'build_probe.sh.proposal').read_text();subprocess.run(['bash','-n',str(D/'build_probe.sh.proposal')],check=True);self.assertNotIn('sdkmanager',shell);self.assertNotIn('curl',shell);self.assertIn('application-debuggable',shell)
if __name__=='__main__':unittest.main(verbosity=2)
