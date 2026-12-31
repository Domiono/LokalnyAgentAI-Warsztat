import hashlib, io, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from model_profiles import PROFILES, ModelProfile, estimated_ram
from bootstrap import download_model

class FullResponse(io.BytesIO):
    status=200
    headers={}

class ModelProfilesTest(unittest.TestCase):
    def test_distinct_models(self):
        self.assertEqual(PROFILES["3"].size,2104932800)
        self.assertEqual(PROFILES["7"].size,4683073536)
        self.assertNotEqual(PROFILES["3"].sha,PROFILES["7"].sha)
        self.assertGreater(estimated_ram(PROFILES["7"].size),8*1024**3)
    def test_compact_bielik(self):
        p=PROFILES["bielik45q4"]; self.assertEqual(p.size,2878886912)
        self.assertEqual(p.sha,"39fb78db7c5e1582d3ef5bded109cd98606aabd5acbb5c98601155174b6763e1")
        self.assertNotEqual(p.filename,PROFILES["bielik45"].filename)
        self.assertGreater(estimated_ram(p.size),int(4.5*1024**3))
        self.assertLess(estimated_ram(p.size),estimated_ram(PROFILES["bielik45"].size))
        self.assertTrue((Path(__file__).parent.parent/"bielik-chatml.jinja").is_file())
    def test_verified_download(self):
        data=b"GGUF"+"test".encode()
        profile=ModelProfile("test","test.gguf","https://example.invalid",len(data),hashlib.sha256(data).hexdigest())
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/profile.filename
            with patch("bootstrap.urllib.request.urlopen",return_value=FullResponse(data)):
                download_model(p,profile)
            self.assertEqual(p.read_bytes(),data)
            self.assertFalse(p.with_suffix(".part").exists())
            with self.assertRaises(FileExistsError):download_model(p,profile)
    def test_bad_download_preserves_existing(self):
        profile=ModelProfile("test","test.gguf","https://example.invalid",8,"0"*64)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/profile.filename
            with patch("bootstrap.urllib.request.urlopen",return_value=FullResponse(b"GGUFtest")):
                with self.assertRaises(ValueError):download_model(p,profile)
            self.assertFalse(p.exists())
            self.assertFalse(p.with_suffix(".part").exists())
