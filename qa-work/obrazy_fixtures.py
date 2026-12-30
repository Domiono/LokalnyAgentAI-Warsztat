"""Synthetic prompts only. No generator, image file or model weights."""
import json


def create(folder):
    recipe = {"prompt": "Latarnia nad morzem", "seed": 137, "width": 512, "height": 512, "steps": 4}
    payload = json.dumps(recipe)
    (folder / "Obraz059.json").write_text(payload, encoding="utf-8")
    (folder / "BlednyObraz059.json").write_text(payload[:-1] + ', "seed": 42}', encoding="utf-8")
