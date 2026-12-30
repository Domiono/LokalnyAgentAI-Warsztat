import unittest

import format_support059 as gate
import public_web
import research

BLENDER = "https://docs.blender.org/manual/en/latest/formats.html"
GODOT = "https://docs.godotengine.org/en/stable/formats.html"
PACKED = "A single .glb file contains mesh data and textures."
EXTERNAL = "Separate .gltf and .bin files refer to external textures."
SUPPORTED = "A model in glTF can export its textures separately."
QUESTION = "Blender Godot GLB glTF texture"


def run(godot, official=True):
    links = [{"url": BLENDER}, {"url": GODOT}]
    seen, previews = [], []

    def read(url):
        seen.append(url)
        rows = [f"Background topic number {i} gives some unrelated context." for i in range(40)]
        rows += [PACKED, EXTERNAL] if url == BLENDER else godot
        html = "<title>Formats</title>" + "".join(f"<p>{x}</p>" for x in rows)
        return public_web.extract(html.encode(), url)

    result = {"scope": "official_docs" if official else "web", "links": links}
    response = research.run(
        QUESTION, QUESTION, search=lambda _: result, reader=read, preview=previews.append)
    return seen, previews, response


class FormatSupport(unittest.TestCase):
    def test_exact_sources_keep_the_late_sentences(self):
        seen, previews, (answer, links, sources) = run([SUPPORTED])
        self.assertEqual(seen, [BLENDER, GODOT])
        self.assertEqual(links, seen)
        self.assertIn("wybrałbym GLB", answer)
        self.assertIn(PACKED, previews[0]["text"])
        self.assertIn(SUPPORTED, previews[1]["text"])
        self.assertEqual(sources[0]["excerpts"][:2], [PACKED, EXTERNAL])
        self.assertEqual(sources[1]["excerpts"][0], SUPPORTED)
        self.assertLessEqual(len(sources[0]["excerpts"]), 32)

    def test_unsupported_claims_do_not_produce_recommendations(self):
        for row in (
            "Older releases do not export textures with glTF and require loading them separately.",
            "A glTF model cannot export its textures separately.",
            "A glTF model can never export textures separately.",
            "Tools may claim they export glTF textures separately, but they don't.",
            "Tools can export glTF textures separatelyTest.",
            "Can I export glTF textures separately?",
            "Textures in glTF can be viewed separately.",
            "Textures can be exported today. Another glTF model was supplied separately.",
            SUPPORTED[:-1],
        ):
            with self.subTest(row=row):
                _, _, (answer, _, _) = run([row])
                self.assertNotIn("wybrałbym GLB", answer)

    def test_conflicting_clauses_or_wrong_authority(self):
        negated = "A single .glb file does not contain model textures."
        self.assertEqual(gate.proof(BLENDER, [PACKED, EXTERNAL, negated]), [])
        self.assertEqual(gate.proof(BLENDER, [PACKED, EXTERNAL.replace("Separate", "No separate")]), [])
        self.assertEqual(gate.proof("https://docs.blender.org.example.org/", [PACKED, EXTERNAL]), [])
        self.assertEqual(gate.proof(GODOT, [PACKED, EXTERNAL]), [])
        self.assertEqual(gate.proof(BLENDER, [SUPPORTED]), [])
        _, _, (answer, _, _) = run([SUPPORTED], official=False)
        self.assertNotIn("wybrałbym GLB", answer)

    def test_only_complete_sentences_are_used(self):
        self.assertEqual(gate.proof(GODOT, [SUPPORTED + " Other unrelated sentence."]), [SUPPORTED])
        self.assertEqual(gate.proof(BLENDER, [PACKED, EXTERNAL.replace(".bin", ".bind")]), [])
        self.assertEqual(gate.proof(BLENDER, [PACKED]), [])
        self.assertEqual(gate.proof(BLENDER, [EXTERNAL]), [])
        self.assertEqual(gate.proof(GODOT, ["x" * 1001 + SUPPORTED]), [])


if __name__ == "__main__":
    unittest.main()
