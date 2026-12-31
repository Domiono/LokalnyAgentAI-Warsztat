"""Compile the actual embedded script after Python string escaping, not its source."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from gui import PAGE

class GuiScriptSyntax066(unittest.TestCase):
    def test_browser_script_is_valid_javascript(self):
        script, = re.findall(r"<script[^>]*>(.*?)</script>", PAGE, re.S)
        # Explicit escape regression always runs, including hosts lacking Node.
        self.assertIn('suggestion.label+"\\n"+suggestion.reason', script)
        node = shutil.which("node")
        if node is None:
            self.skipTest("Node unavailable; literal newline escape assertion passed")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bob-page.js"
            path.write_text(script, encoding="utf-8")
            result = subprocess.run([node, "--check", str(path)], capture_output=True,
                                    text=True, encoding="utf-8", timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
