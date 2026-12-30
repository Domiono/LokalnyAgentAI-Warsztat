"""Cross-check the recipe itself, independent of any post-export asset inspection."""
import itertools
import unittest
from pathlib import Path

from creative_templates import KINDS, expand
from template_preset import SIZES


class TestPropGeometry(unittest.TestCase):
    def assert_geometry(self, kind, dimensions):
        w, d, h = dimensions
        recipe = expand({"kind": kind, "width": w, "depth": d, "height": h,
                         "primary_color": [.2, .3, .4], "secondary_color": [.4, .4, .4],
                         "surface": "wood"})
        parts = recipe["parts"]
        self.assertLessEqual(len(parts), 40)
        # No rotations in these templates. Check each contact face, not just totals.
        limits = []
        for part in parts:
            self.assertEqual(part["rotation"], [0, 0, 0])
            self.assertIn(part["shape"], ("box", "cylinder"))
            limits.append([(v - s / 2, v + s / 2) for v, s in zip(part["position"], part["size"])])
        for axis, (lower, upper) in enumerate(((-w / 2, w / 2), (-d / 2, d / 2), (0, h))):
            self.assertAlmostEqual(lower, min(p[axis][0] for p in limits))
            self.assertAlmostEqual(upper, max(p[axis][1] for p in limits))
        adjacent = [set() for _ in parts]
        for i, j in itertools.combinations(range(len(parts)), 2):
            overlap = [min(a[1], b[1]) - max(a[0], b[0]) for a, b in zip(limits[i], limits[j])]
            self.assertLessEqual(min(overlap), 1e-8, (parts[i]["name"], parts[j]["name"]))
            if min(overlap) >= -1e-8 and sum(v > 1e-8 for v in overlap) == 2:
                adjacent[i].add(j)
                adjacent[j].add(i)
        seen = {0}
        queue = [0]
        while queue:
            for j in adjacent[queue.pop()] - seen:
                queue.append(j)
                seen.add(j)
        self.assertEqual(set(range(len(parts))), seen, kind)

    def test_envelopes_and_supports(self):
        for kind, nominal in zip(KINDS, SIZES):
            for dimensions in [nominal, *itertools.product((.12, 12), (.12, 5), (.15, 8))]:
                with self.subTest(kind=kind, dimensions=dimensions):
                    self.assert_geometry(kind, dimensions)

    def test_remote_and_windows_templates_match_in_checkout(self):
        package = Path(__file__).resolve().parents[1]
        other = package.parent / "creative" / "creative_templates.py"
        if other.is_file():
            self.assertEqual(other.read_bytes(), (package / other.name).read_bytes())
