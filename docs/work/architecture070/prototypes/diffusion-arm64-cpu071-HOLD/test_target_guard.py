"""Host-only preprocessor negative test. Positive uses deliberate synthetic macros, not ARM64 evidence."""
import pathlib,subprocess
D=pathlib.Path(__file__).parent
base=['-D__clang__=1','-D__ANDROID__=1','-D__aarch64__=1','-D__ANDROID_API__=28','-D__ANDROID_MIN_SDK_VERSION__=28']
def run(compiler,lang,flags):
 return subprocess.run([compiler,'-E','-Werror','-x',lang,*flags,'-include',str(D/'android_target_guard.h'),'-'],input=b'int example;\n',stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
for compiler,lang in [('gcc','c'),('g++','c++')]:
 assert run(compiler,lang,[]).returncode!=0
 assert run(compiler,lang,base).returncode==0
 for old,new in [('-D__clang__=1',None),('-D__ANDROID__=1',None),('-D__aarch64__=1',None),('-D__ANDROID_API__=28','-D__ANDROID_API__=27'),('-D__ANDROID_MIN_SDK_VERSION__=28','-D__ANDROID_MIN_SDK_VERSION__=29')]:
  mutated=[x for x in base if x!=old]+([new] if new else [])
  assert run(compiler,lang,mutated).returncode!=0,(compiler,mutated)
print('PASS two real host compiler rejections + 2 deliberately synthetic macro positives + 10 wrong-macro negatives; NOT Android build')
