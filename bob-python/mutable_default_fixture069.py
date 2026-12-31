FILES={
 "records.py":b"def append_entry(value, entries=[]):\r\n    entries.append(value)\r\n    return entries\r\n",
 "test_records.py":b'from records import append_entry\n\ndef test_defaults():\n    assert append_entry("A")==["A"]\n    assert append_entry("B")==["B"]\n    assert append_entry("C")==["C"]\n\ndef test_explicit():\n    bag = ["seed"]\n    assert append_entry("X", bag)==["seed","X"]\n    assert bag==["seed","X"]\n    assert append_entry("Y", bag)==["seed","X","Y"]\n    assert bag==["seed","X","Y"]\n',
}
TARGET="records.py";TEST="test_records.py";EXPECTED=FILES[TARGET].replace(b"entries=[]):\r\n",b"entries=None):\r\n    if entries is None:\r\n        entries = []\r\n")
ALT={
 "mapping.py":b"def set_entry(key, value, data={}):\n    data[key] = value\n    return data\n",
 "test_mapping.py":b'from mapping import set_entry as put\n\ndef test_defaults():\n    assert put("a",1)=={"a":1}\n    assert put("b",2)=={"b":2}\n    assert put("c",3)=={"c":3}\n\ndef test_explicit():\n    existing = {"seed":1}\n    assert put("x",2,existing)=={"seed":1,"x":2}\n    assert existing=={"seed":1,"x":2}\n    assert put("seed",5,existing)=={"seed":5,"x":2}\n    assert existing=={"seed":5,"x":2}\n',
}
ALT_TARGET="mapping.py";ALT_TEST="test_mapping.py";ALT_EXPECTED=ALT[ALT_TARGET].replace(b"data={}):\n",b"data=None):\n    if data is None:\n        data = {}\n")
GOAL="Funkcja Python miesza wpisy z poprzednich wywołań, popraw to"
READ="Lista Python pamięta stare wpisy, tylko sprawdź"
