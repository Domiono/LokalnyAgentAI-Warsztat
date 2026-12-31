"""Fail closed unless actual native instrumentation returns proof."""
import pathlib,re,sys
def verify(text):
    fields={}
    for k,v in re.findall(r"^INSTRUMENTATION_RESULT: (\w+)=(.*)$",text,re.M):
        if k in fields:raise ValueError("Duplicate result field")
        fields[k]=v.strip()
    expected={"result":"NATIVE_ABI_LIFECYCLE_PASS","abi":"x86_64","two_actual_native_calls":"true","two_binder_deaths":"true","model_loaded":"false"}
    if any(fields.get(k)!=v for k,v in expected.items()):raise ValueError("Missing or incorrect native proof")
    if len(re.findall(r"^INSTRUMENTATION_CODE: -1\s*$",text,re.M))!=1 or "INSTRUMENTATION_FAILED" in text:raise ValueError("Instrumentation did not succeed")
    pids=[int(fields[k]) for k in ("host_pid","worker1_pid","worker2_pid")]
    if min(pids)<=0 or len(set(pids))!=3:raise ValueError("Worker not separate/restarted")
    return "Verified actual native ABI lifecycle; no model"
if __name__=="__main__":print(verify(pathlib.Path(sys.argv[1]).read_text()))
