import unittest
from verify_instrumentation import verify
class ProofGate(unittest.TestCase):
 def setUp(self):
  self.sample="\n".join("INSTRUMENTATION_RESULT: "+k+"="+v for k,v in {
   "result":"NATIVE_ABI_LIFECYCLE_PASS","abi":"x86_64","host_pid":"11","worker1_pid":"12","worker2_pid":"13","two_actual_native_calls":"true","two_binder_deaths":"true","model_loaded":"false"}.items())+"\nINSTRUMENTATION_CODE: -1\n"
 def test_shape_only(self):self.assertIn("Verified actual",verify(self.sample))
 def test_reject_incomplete(self):
  for altered in [self.sample.replace("worker2_pid=13","worker2_pid=12"),self.sample.replace("NATIVE_ABI_LIFECYCLE_PASS","NATIVE_ABI_LIFECYCLE_FAIL"),self.sample.replace("two_binder_deaths=true","two_binder_deaths=false"),self.sample.replace("abi=x86_64","abi=arm64-v8a"),self.sample.replace("CODE: -1","CODE: 0"),self.sample+"INSTRUMENTATION_FAILED\n",self.sample+"INSTRUMENTATION_RESULT: model_loaded=true\n"]:
   with self.subTest(altered=altered),self.assertRaises(ValueError):verify(altered)
if __name__=="__main__":unittest.main()
