"""Desktop and Android share these raw-pixel checksums, before optional PNG encoding."""
from pathlib import Path
import math
import unittest
import zlib

from material_jobs import TYPES, generate_maps, png_bytes, preset
from pbr_verify054 import _scan
from surface_detail059 import SurfaceDetail

CHECKS = {
    "asphalt": "c3119167 bda16465 862a05c8 f21a6bb1",
    "brick": "73684984 e194f0ba 476843f3 44f14df8",
    "concrete": "f15abaa3 a9531fb1 ff2108df 2e8fe1d9",
    "wood": "51eeae77 ae2f58c7 95a0bfaa ae1065e5",
    "stone": "5fcb62d8 a34fb642 3aac2d38 0f1e3965",
    "metal": "c56ca573 44b1ced1 001a13a5 d58524a2",
    "fabric": "b335e4f5 dd3271a4 b1997e89 8bd30736",
    "sand": "d7d41c41 192706bb 0677eb12 fe76316c",
}


class TestSurfaceDetail(unittest.TestCase):
    def test_pixel_parity_and_tile_edges(self):
        self.assertEqual(set(CHECKS), set(TYPES))
        for kind, expected in CHECKS.items():
            with self.subTest(kind=kind):
                maps = generate_maps(preset(kind, 256, 1234))
                self.assertEqual(list(maps), ["basecolor.png", "normal.png", "roughness.png", "height.png"])
                self.assertEqual(" ".join(f"{zlib.crc32(buf):08x}" for buf, _ in maps.values()), expected)
                for name, (buf, channels) in maps.items():
                    stride = channels * 256
                    self.assertEqual(len(buf), stride * 256)
                    seams, decoded = _scan(png_bytes(256, 256, buf, channels), 256, channels)
                    self.assertTrue(seams)
                    self.assertEqual(b"".join(decoded[i+1:i+stride+1]
                                               for i in range(0, len(decoded), stride+1)), buf)
                    self.assertEqual(buf[:stride], buf[-stride:], name)
                    for off in range(0, len(buf), stride):
                        self.assertEqual(buf[off:off+channels], buf[off+stride-channels:off+stride], name)
                    self.assertGreater(max(buf)-min(buf), 5, name)
                normal = maps["normal.png"][0]
                for i in range(0, len(normal), 3 * 193):
                    norm = math.sqrt(sum((c/127.5 - 1)**2 for c in normal[i:i+3]))
                    self.assertAlmostEqual(norm, 1, delta=.008)

    def test_seed_scale_and_roughness(self):
        for kind in TYPES:
            for n, scale in ((256, 8), (512, 3), (1024, 1)):
                with self.subTest(kind=kind, n=n):
                    first = SurfaceDetail(kind, n, scale, 0, .28)
                    rough = SurfaceDetail(kind, n, scale, 0, .72)
                    other = SurfaceDetail(kind, n, scale, 2147483647, .28)
                    for x, y in ((4, 19), (0, 0), (89, 73), (114, 55)):
                        a = first.sample(x, y)
                        b = rough.sample(x, y)
                        self.assertEqual(a[:2], b[:2])
                        self.assertAlmostEqual(b[2] - a[2], .44)
                        self.assertNotEqual(a, other.sample(x, y))
                        self.assertEqual(a, first.sample(x+n-1, y+n-1))

    def test_workflow_and_desktop_share_implementation(self):
        app = Path(__file__).resolve().parents[1]
        for name in ("surface_detail059.py", "material_jobs.py"):
            script = app.parent / "creative" / name
            if script.is_file():
                self.assertEqual((app/name).read_bytes(), script.read_bytes())
