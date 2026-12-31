import unittest
from verify_instrumentation import verify
class Gate(unittest.TestCase):
 def setUp(self):
  fields={"result":"CAPI_APP_NAMESPACE_PASS","abi":"x86_64","host_pid":"11","worker1_pid":"12","worker2_pid":"13","two_actual_native_calls":"true","two_binder_deaths":"true","model_loaded":"false","capi_version":"1.2.0"}
  for w in ("worker1_","worker2_"):
   fields.update({w+"rss_before_kb":"50000",w+"rss_after_kb":"60000",w+"rss_hwm_kb":"63000",w+"pss_before_kb":"30000",w+"pss_after_kb":"40000"})
  self.sample="\n".join("INSTRUMENTATION_RESULT: "+k+"="+v for k,v in fields.items())+"\nINSTRUMENTATION_CODE: -1\n"
 def test_shape_only(self):self.assertIn("Verified",verify(self.sample))
 def test_reject(self):
  for x in [self.sample.replace("worker2_pid=13","worker2_pid=12"),self.sample.replace("capi_version=1.2.0","capi_version=1.1.0"),self.sample.replace("two_binder_deaths=true","two_binder_deaths=false"),self.sample.replace("model_loaded=false","model_loaded=true"),self.sample.replace("worker2_rss_hwm_kb=63000","worker2_rss_hwm_kb=400000"),self.sample.replace("worker2_rss_after_kb=60000","worker2_rss_after_kb=70000"),self.sample.replace("worker2_pss_after_kb=40000","worker2_pss_after_kb=0"),self.sample.replace("INSTRUMENTATION_CODE: -1","INSTRUMENTATION_CODE: 0")]:
   with self.subTest(x=x),self.assertRaises(ValueError):verify(x)
if __name__=="__main__":unittest.main()
