AUDIO={"audio_loader.py":b'import json\nsettings = json.load(open("audio.json", encoding="utf-8"))\ndef audio_volume():\n    return settings["volume"]\n',
       "audio.json":b'{\r\n  "voluem": 73,\r\n  "muted": false\r\n}\r\n',
       "audio.schema.json":b'{"type":"object","properties":{"volume":{"type":"number"},"muted":{"type":"boolean"}},"required":["volume"],"additionalProperties":false}'}
SAVE={"save_loader.py":b"import json\nsettings = json.load(open('prefs.json'))\ndef save_destination():\n    return settings['save_path']\n",
      "prefs.json":b'{"save_pth": "folder-moj", "enabled": true}\n',
      "prefs.schema.json":b'{"type":"object","properties":{"save_path":{"type":"string"},"enabled":{"type":"boolean"}},"required":["save_path"],"additionalProperties":false}'}
CASES=[(AUDIO,"Dźwięk nie działa, popraw to","audio.json",b'"voluem"',b'"volume"'),(SAVE,"Zapis nie działa, ogarnij to","prefs.json",b'"save_pth"',b'"save_path"')]
