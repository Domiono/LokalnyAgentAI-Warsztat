import hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
files=("bob-android/src/pl/localagent/ai/MainActivity.java","bob-android/src/pl/localagent/ai/PhotoImportSnapshot069.java","bob-android/src/pl/localagent/ai/BitmapRgb065.java","bob-android/src/pl/localagent/ai/PhotoMaterialEngine.java","bob-android/TestPhotoImportSnapshot069.java","bob-python/material_photo.py","creative/material_photo.py","bob-python/tests/photoimport_reference069.py","bob-python/tests/test_photoimport069.py","bob-python/browser_photoimport069.py","qa-work/android_photoimport069.py","qa-work/run_photoimport069.sh",".github/workflows/bob-photoimport069.yml")
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
assert (root/"bob-python/material_photo.py").read_bytes()==(root/"creative/material_photo.py").read_bytes()
