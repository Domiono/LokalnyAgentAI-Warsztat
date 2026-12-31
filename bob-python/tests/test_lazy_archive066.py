import os,tempfile,unittest,sqlite3,base64,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State,browser_media_result066,PhotoOnlyModel
from lazy_archive_fixture066 import png,archive
class LazyArchive(unittest.TestCase):
 def test_preview_small_and_exact_ref_download(self):
  with tempfile.TemporaryDirectory() as td,patch.object(Path,"home",return_value=Path(td)):
   state=State(Workspace(td),Memory(":memory:"),PhotoOnlyModel(),False)
   try:
    media=png();actual=archive(0)
    mid=state.chat.add("assistant","QA synthetic",media,archive=actual)
    ref=state.chat.add("assistant","QA ref",media_ref=mid)
    # SQLite authorizer records read columns: PNG + archive metadata is fine,
    # but no archive payload may appear in preview result.
    before=state.chat.media(mid);after=state.action("chat_media",{"id":mid,"preview_only":True})
    self.assertEqual(base64.b64decode(after["data"]),media)
    self.assertTrue(after["has_archive"]);self.assertNotIn("archive",after)
    self.assertEqual(base64.b64decode(before["archive"]),actual)
    legacy=len(json.dumps(before).encode());thin=len(json.dumps(after).encode())
    self.assertGreater(legacy-thin,9*1024*1024)
    self.assertEqual(state.chat.download_archive066(mid),actual)
    self.assertEqual(state.chat.download_archive066(ref),actual)
    state.chat.clear()
    with self.assertRaises(ValueError):state.chat.download_archive066(mid)
    with self.assertRaises(ValueError):state.chat.download_archive066(True)
    print(f"Actual JSON bytes preview: legacy {legacy}, lazy {thin}, saved {legacy-thin}; identical archive {len(actual)} bytes")
   finally:state.m.db.close()
 def test_filter_http_payload_legacy_direct_response_untouched(self):
  original={"history":[],"model_archive":"large","photo_image":"png","answer":"x"}
  self.assertEqual(browser_media_result066(original),{"history":[],"answer":"x"})
  self.assertEqual(original["model_archive"],"large")
  self.assertEqual(browser_media_result066({"chat":original}),{"chat":{"history":[],"answer":"x"}})
  self.assertEqual(browser_media_result066({"data":"png","has_archive":True}),{"data":"png","has_archive":True})
if __name__=="__main__":unittest.main()
