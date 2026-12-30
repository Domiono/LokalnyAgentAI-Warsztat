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
        return {part["name"]: part for part in parts}

    def test_envelopes_and_supports(self):
        for kind, nominal in zip(KINDS, SIZES):
            for dimensions in [nominal, *itertools.product((.12, 12), (.12, 5), (.15, 8))]:
                with self.subTest(kind=kind, dimensions=dimensions):
                    self.assert_geometry(kind, dimensions)

    def test_detail_and_load_thresholds(self):
        for kind, dims, name, present in [
                ("bench", (1.95, .53, .9), "support_2", False),
                ("bench", (1.951, .53, .9), "support_2", True),
                ("bench", (12, .53, .9), "back_support_5", True),
                ("table", (1.4, 1.799, .9), "center_leg_0", False),
                ("table", (1.4, 1.8, .9), "center_leg_0", True),
                ("stool", (.33, .38, .45), "footrest_x_0_1", True),
                ("fence", (12, .12, 1), "post_cap_6", True),
                ("bollard", (.2, .2, .349), "top_disk", False),
                ("bollard", (.2, .2, .35), "top_disk", True),
                ("streetlamp", (.6, .2, .499), "collar", False),
                ("streetlamp", (.6, .2, .5), "collar", True),
                ("streetlamp", (.6, .2, .625), "fin_3", True)]:
            with self.subTest(kind=kind, dimensions=dims):
                self.assertEqual(name in self.assert_geometry(kind, dims), present)
        crate = self.assert_geometry("crate", (.6, .4, .35))
        self.assertIn("hinge_1", crate)
        lid, body = crate["lid_0"], crate["body_2"]
        self.assertAlmostEqual(lid["position"][2] - lid["size"][2]/2,
                               body["position"][2] + body["size"][2]/2)
        cabinet = self.assert_geometry("cabinet", (.8, .4, .85))
        handle, stile = cabinet["handle_0"], cabinet["stile_0_1"]
        gap = (stile["position"][1] - stile["size"][1]/2
               - handle["position"][1] - handle["size"][1]/2)
        self.assertGreater(gap, .025)

    def test_remote_and_windows_templates_match_in_checkout(self):
        package = Path(__file__).resolve().parents[1]
        other = package.parent / "creative" / "creative_templates.py"
        if other.is_file():
            self.assertEqual(other.read_bytes(), (package / other.name).read_bytes())
