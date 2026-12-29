import unittest
from unittest.mock import patch
import web_search
class TestFallback(unittest.TestCase):
 def test_technical_both_distinct_sources(self):
  with patch.object(web_search,"general_html",side_effect=ValueError("blocked")) as general,patch.object(web_search,"specialized",side_effect=[ValueError("repo unavailable"),{"provider":"Wikipedia only","links":[{"url":"https://example.org/a"}]}]) as f:
   r=web_search.search("Python HTML parser")
   self.assertEqual(f.call_args_list[0].args,("github","Python HTML parser"));self.assertEqual(f.call_args_list[1].args,("wiki","Python HTML parser"))
   self.assertEqual(general.call_count,1);self.assertEqual(f.call_count,2);self.assertEqual(r["scope"],"wiki");self.assertIn("GitHub niedostępne",r["provider"])
 def test_general_no_github_and_no_repeat(self):
  with patch.object(web_search,"general_html",side_effect=ValueError("blocked")) as general,patch.object(web_search,"specialized",side_effect=ValueError("blocked")) as f:
   with self.assertRaises(ValueError):web_search.search("Historia Krakowa")
   self.assertEqual(general.call_count,1);self.assertEqual(f.call_args_list[0].args,("wiki","Historia Krakowa"));self.assertEqual(f.call_count,1)
 def test_technical_primary_success_no_extra(self):
  with patch.object(web_search,"general_html",side_effect=ValueError("blocked")),patch.object(web_search,"specialized",return_value={"provider":"GitHub only","links":[{"url":"https://example.org/"}]}) as f:
   r=web_search.search("Python HTML parser");self.assertEqual(r["scope"],"github");self.assertEqual(f.call_count,1)
if __name__=="__main__":unittest.main()
