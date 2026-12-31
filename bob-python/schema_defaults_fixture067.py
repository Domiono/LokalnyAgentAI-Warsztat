TASK="Konfiguracja nie dziala, napraw wedlug schematu"
CONFIG=b'{\r\n  "title": "Bob",\r\n  "count": 3\r\n}\r\n'
SCHEMA=b'{"type":"object","properties":{"title":{"type":"string"},"count":{"type":"number"},"active":{"type":"boolean","default":true},"scale":{"type":"number","default":2}},"required":["title","count","active","scale"],"additionalProperties":false}\n'
EXPECTED=CONFIG.replace(b'3\r\n}',b'3,\r\n  "active": true,\r\n  "scale": 2\r\n}')
FILES={"settings.json":CONFIG,"settings.schema.json":SCHEMA}
