import json
from pypi_info059 import parse
FILES={"Start.py":b"import PIL\nimport yaml\nimport internal_widget\n","requirements.txt":b"# prazdny\n"}
Q="Sprawdz brakujace biblioteki Python dla Start.py w PyPI"
EXPECTED="Znane brakujące deklaracje: 2; potwierdzono w PyPI 2/2; bez odczytu 0; nierozpoznane importy pominięte 1."
def raw(name):
 assert name in ("Pillow","PyYAML"),name
 return json.dumps({"info":{"name":name,"version":"9.1.2" if name=="Pillow" else "6.2.1","requires_python":">=3.9"},"urls":[{"yanked":False,"packagetype":"bdist_wheel"}]}).encode()
def read(name):return parse(raw(name),name)
