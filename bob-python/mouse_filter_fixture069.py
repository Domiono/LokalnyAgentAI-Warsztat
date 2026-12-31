from missing_signal_fixture068 import FILES,SECOND_FILES,EXPECTED,SECOND_EXPECTED
def scene(raw,name,status):
 nl=b"\r\n" if b"\r\n" in raw else b"\n"
 raw=raw.replace(b'script = ExtResource("1")',b'offset_right = 640.0'+nl+b'offset_bottom = 480.0'+nl+b'script = ExtResource("1")')
 raw=raw.replace(b'text = "'+name+b'"',b'offset_left = 20.0'+nl+b'offset_top = 30.0'+nl+b'offset_right = 160.0'+nl+b'offset_bottom = 90.0'+nl+b'mouse_filter = 2'+nl+b'text = "'+name+b'"')
 raw=raw.replace(b'text = "'+status+b'"',b'offset_left = 200.0'+nl+b'offset_top = 30.0'+nl+b'offset_right = 380.0'+nl+b'offset_bottom = 90.0'+nl+b'mouse_filter = 2'+nl+b'text = "'+status+b'"')
 return raw
SCENE=scene(EXPECTED,b"Play",b"Ready")
SECOND_SCENE=scene(SECOND_EXPECTED,b"ContinueGame",b"Waiting")
FILES={**FILES,"Menu.tscn":SCENE}
SECOND_FILES={**SECOND_FILES,"Menu.tscn":SECOND_SCENE}
GOAL="Przycisk nie reaguje na kliknięcie, popraw to"
SECOND_GOAL="Klikam przycisk i nic się nie dzieje, napraw to"
READ="Przycisk nie reaguje na kliknięcie, tylko sprawdź"
EXPECTED=SCENE.replace(b"mouse_filter = 2",b"mouse_filter = 0",1)
SECOND_EXPECTED=SECOND_SCENE.replace(b"mouse_filter = 2",b"mouse_filter = 0",1)
