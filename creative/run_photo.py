import json,sys,shutil,tempfile
from pathlib import Path
from photo_jobs import PhotoJobs
request=json.loads(Path(sys.argv[1]).read_text())
with tempfile.TemporaryDirectory() as d:
    jobs=PhotoJobs(d)
    p=jobs.prepare(request["prompt"],request["steps"],request["seed"])
    r=jobs.render(p["job_id"],sys.argv[2],sys.argv[3])
    output=Path(sys.argv[4]);output.mkdir()
    shutil.copyfile(r["image"],output/"image.png")
    r["image"]="image.png"
    (output/"report.json").write_text(json.dumps(r,indent=2))
    print(json.dumps(r,indent=2))
