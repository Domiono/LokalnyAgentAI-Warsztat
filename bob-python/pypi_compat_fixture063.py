import json
from pypi_compat063 import parse
Q="Porownaj wersje pakietu DemoLib 1.0.0 i 2.0.0 dla Pythona 3.11 w PyPI"
BAD="Porownaj wersje pakietu private-key 1.0.0 i 2.0.0 dla Pythona 3.11 w PyPI"
EXPECTED="potwierdzone wydania 2/2"
def read(name,version):
 assert name=="DemoLib" and version in ("1.0.0","2.0.0")
 raw=json.dumps({"info":{"name":name,"version":version,"requires_python":">=3.8,<3.12" if version=="1.0.0" else ">=3.12"},"urls":[{"yanked":False,"packagetype":"bdist_wheel"}]}).encode()
 return parse(raw,name,version)
