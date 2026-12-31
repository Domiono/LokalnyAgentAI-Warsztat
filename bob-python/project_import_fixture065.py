TASK="Sprawdz brakujace lokalne importy Python"
FILES={
 "main.py":"import srcpkg.live as live\nimport srcpkg.gone as gone\nimport requests\nimport dual.missing\n",
 "src/srcpkg/__init__.py":"",
 "src/srcpkg/live.py":"from . import utility\n",
 "src/srcpkg/utility.py":"",
 "src/srcpkg/panel.py":"from .gone import x as z\nfrom .live import y\n",
 "dual/__init__.py":"",
 "src/dual/__init__.py":"",
 "pkg/__init__.py":"",
 "pkg/sub/__init__.py":"",
 "pkg/sub/worker.py":"from ..gone import fn\nfrom ..present import fn as present\n",
 "pkg/present.py":"'''\nfrom pkg.imaginary import fake\n'''\n",
}
