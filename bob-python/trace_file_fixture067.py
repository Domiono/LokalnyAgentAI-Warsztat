FILES={"main.py":b'with open("data/prce.json", "r", encoding="utf-8") as handle:\n    print(handle.read())\n',"data/price.json":b'{"price":108}\n'}
TASK='Napraw ten błąd\nTraceback (most recent call last):\n  File "/private_example/main.py", line 1, in <module>\n    with open("data/prce.json", "r", encoding="utf-8") as handle:\nFileNotFoundError: [Errno 2] No such file or directory: \'data/prce.json\''
EXPECTED=FILES["main.py"].replace(b"prce.json",b"price.json")
