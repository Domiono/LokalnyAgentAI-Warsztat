from pathlib import Path
import re,sys
def verify(report,crash):
    p=re.findall(r'^C_API_NO_MODEL_VERSION_AND_NULL_GUARDS_PASS version=1\.2\.0 pid=([1-9][0-9]*) abi=x86_64 model_loaded=false\s*$',report,re.M)
    if len(p)!=2 or len(set(p))!=2 or crash.strip():raise ValueError('Native clean two-process evidence missing')
    return 'Verified two native C API calls/guard cycles and clean process exit; model not loaded'
if __name__=='__main__':print(verify(Path(sys.argv[1]).read_text(),Path(sys.argv[2]).read_text()))
