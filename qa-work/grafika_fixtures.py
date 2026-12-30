"""Valid declarative cube and a duplicate-key file for both chat interfaces."""
import json


def create(folder):
    recipe = {"name": "sample", "materials": [
        {"id": "red", "texture": "wood", "color": [.52, .12, .08], "roughness": .54, "metallic": 0}
    ], "parts": [
        {"name": "woodblock", "shape": "box", "material": "red", "size": [.42, .20, .04],
         "position": [0, 0, .02], "rotation": [0, 0, 0], "bevel": .004}
    ]}
    raw = json.dumps(recipe, separators=(",", ":"))
    (folder/"Recepta059.json").write_text(raw, encoding="utf-8")
    (folder/"Bledna059.json").write_text('{"name":"bad",'+raw[1:], encoding="utf-8")
