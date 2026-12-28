import json,sys
from pathlib import Path
from material_jobs import generate,validate
recipe=validate(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
print(json.dumps(generate(recipe,sys.argv[2]),ensure_ascii=False,indent=2))
