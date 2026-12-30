"""Equivalent punctuation cases to the Android command parser regression."""
import unittest

import material_chat059
import recipe_import059
import sketch_edit059
import sketch_history059
import sketch_material059
import surface_transfer059


class TestGraphicInput(unittest.TestCase):
    def test_punctuation_and_long_internal_run(self):
        run = "?"*7900
        filename = "Mapy/Blat V1.2.json"
        for text in ("To jest pytanie? Nie zmieniaj szkicu 3D.", run+"x",
                     "Przygotuj render szkicu 3D z PBR"+run+"x"):
            for fn in (sketch_edit059.request, sketch_history059.request, sketch_material059.request,
                       surface_transfer059.request, material_chat059.change, recipe_import059.request):
                self.assertIsNone(fn(text))
        load = "Wczytaj receptę 3D z pliku "+filename
        self.assertEqual(recipe_import059.request(load+run+"x"), filename+run+"x")
        self.assertEqual(recipe_import059.request(load+".!?"), filename)
        self.assertEqual(recipe_import059.request(load+run), filename)
        for suffix in ("", ". ", " ? !. ", run):
            self.assertEqual(sketch_edit059.request("Ustaw szerokość szkicu 3D na 1,75 m"+suffix),
                             ("szerokosc", "1,75 m"))
            self.assertEqual(sketch_history059.request("Cofnij zmianę szkicu 3D"+suffix), "undo")
            self.assertEqual(sketch_material059.request("Przygotuj teksturę PBR dla szkicu 3D"+suffix), (1, ""))
            self.assertEqual(surface_transfer059.request("Przygotuj render szkicu 3D z PBR"+suffix), "")
            self.assertEqual(material_chat059.change("Ustaw szorstkość ostatniego materiału PBR na 0,35"+suffix),
                             ("roughness", "0,35"))
