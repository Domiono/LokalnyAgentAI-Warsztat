from godot_startup_fixture062 import FILES as START
from pbr_project_fixture062 import png
FILES={**START,"export_presets.cfg":b'[preset.0]\nplatform="Android"\n[preset.0.options]\narchitectures/arm64-v8a=false\nkeystore/release_password="SYNTHETIC_IGNORED_FIELD"\n',"texture.png":png(8,8,3,bytes([120,140,160]*64))}
EXPECTED=("1. Start gry: 2 brakujących jawnych ścieżek","missing_base.gd","missing.tres","2. Eksport Android: presety 1, ARM64 włączone 0, wyłączone 1, niepotwierdzone 0","3. Tekstury: Szacunek tekstur PNG w RGBA8: 1 nagłówków, razem 256 B","nie potwierdzenie gotowości")
