import hashlib,io,tempfile,unittest,os
from pathlib import Path
from unittest.mock import patch
from model_profiles import ModelProfile
from bootstrap import download_model
from model_transfer065 import partial_path,remaining_bytes,RESERVE

DATA=b"GGUF"+b"0123456789"*30000
class Response(io.BytesIO):
    def __init__(self,data,status=200,headers=None):
        super().__init__(data);self.status=status;self.headers=headers or {}

class TestResume(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.profile=ModelProfile("Fixture","test.gguf","https://example.invalid",len(DATA),hashlib.sha256(DATA).hexdigest())
        self.target=self.root/self.profile.filename;self.part=partial_path(self.target)
    def tearDown(self):self.temp.cleanup()
    def test_interruption_then_range(self):
        cut=len(DATA)//2
        with patch("bootstrap.urllib.request.urlopen",return_value=Response(DATA[:cut])):
            with self.assertRaisesRegex(OSError,"Częściowy plik zachowany"):download_model(self.target,self.profile)
        self.assertFalse(self.target.exists());self.assertEqual(self.part.read_bytes(),DATA[:cut])
        self.assertEqual(remaining_bytes(self.target,len(DATA)),len(DATA)-cut+RESERVE)
        with patch("bootstrap.urllib.request.urlopen",return_value=Response(DATA[cut:],206,{"Content-Range":f"bytes {cut}-{len(DATA)-1}/{len(DATA)}","Content-Length":str(len(DATA)-cut)})) as request:
            download_model(self.target,self.profile)
        self.assertEqual(request.call_args[0][0].get_header("Range"),f"bytes={cut}-")
        self.assertEqual(self.target.read_bytes(),DATA);self.assertFalse(self.part.exists())
    def test_server_ignores_range_restarts_without_duplication(self):
        self.part.write_bytes(DATA[:25])
        with patch("bootstrap.urllib.request.urlopen",return_value=Response(DATA)):
            download_model(self.target,self.profile)
        self.assertEqual(self.target.read_bytes(),DATA)
    def test_wrong_range_preserves_partial(self):
        old=DATA[:25];self.part.write_bytes(old)
        with patch("bootstrap.urllib.request.urlopen",return_value=Response(DATA[26:],206,{"Content-Range":f"bytes 26-{len(DATA)-1}/{len(DATA)}"})):
            with self.assertRaisesRegex(ValueError,"zakresu"):download_model(self.target,self.profile)
        self.assertEqual(self.part.read_bytes(),old);self.assertFalse(self.target.exists())
    def test_corrupt_prefix_fails_full_sha(self):
        self.part.write_bytes(b"X"*25)
        with patch("bootstrap.urllib.request.urlopen",return_value=Response(DATA[25:],206,{"Content-Range":f"bytes 25-{len(DATA)-1}/{len(DATA)}"})):
            with self.assertRaisesRegex(ValueError,"SHA-256"):download_model(self.target,self.profile)
        self.assertFalse(self.part.exists());self.assertFalse(self.target.exists())
    def test_complete_prefix_verified_without_transfer(self):
        self.part.write_bytes(DATA)
        with patch("bootstrap.urllib.request.urlopen",side_effect=AssertionError("network")):
            download_model(self.target,self.profile)
        self.assertEqual(self.target.read_bytes(),DATA)
    def test_real_loopback_interrupted_and_resumed(self):
        from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
        from threading import Thread
        cut=120000;calls=[];errors=[]
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(handler):
                asked=handler.headers.get("Range");calls.append(asked)
                handler.send_response(200 if asked is None else 206)
                if asked is None:
                    handler.send_header("Content-Length",str(len(DATA)))
                    payload=DATA[:cut]
                else:
                    if asked!=f"bytes={cut}-":errors.append(asked)
                    handler.send_header("Content-Range",f"bytes {cut}-{len(DATA)-1}/{len(DATA)}")
                    handler.send_header("Content-Length",str(len(DATA)-cut))
                    payload=DATA[cut:]
                handler.end_headers()
                handler.wfile.write(payload);handler.wfile.flush()
                handler.close_connection=True
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread=Thread(target=server.serve_forever,daemon=True);thread.start()
        self.profile=ModelProfile("Fixture","test.gguf",f"http://127.0.0.1:{server.server_port}/fixture",len(DATA),hashlib.sha256(DATA).hexdigest())
        try:
            with self.assertRaises((OSError,ValueError)):download_model(self.target,self.profile)
            self.assertEqual(self.part.read_bytes(),DATA[:cut])
            download_model(self.target,self.profile)
            self.assertEqual(self.target.read_bytes(),DATA)
            self.assertEqual(calls,[None,f"bytes={cut}-"]);self.assertEqual(errors,[])
            print(f"PASS actual loopback: retained {cut} B, resumed {len(DATA)-cut} B, exact SHA")
        finally:server.shutdown();server.server_close();thread.join(5)
    def test_preserve_existing(self):
        self.target.write_bytes(b"existing")
        with patch("bootstrap.urllib.request.urlopen",side_effect=AssertionError("network")):
            with self.assertRaises(FileExistsError):download_model(self.target,self.profile)
        self.assertEqual(self.target.read_bytes(),b"existing")
if __name__=="__main__":unittest.main()
