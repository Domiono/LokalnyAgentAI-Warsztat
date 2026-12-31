FILES={"Camera.py":b"def camera_speed(x,y):\r\n    return x + y + 7\r\n","Audio.py":b"def audio_mix(a,b):\n  return a + b / 2\n",
       "Screen.py":b"from Camera import camera_speed as speed\nresponse = speed(2,3)\n"}
SAVE1="Zapamietaj testy w Camera.py dla 2 i 3 wynik 13 oraz 4 i 5 wynik 27 oraz 0 i 4 wynik 7"
SAVE2="Zapamietaj testy w Audio.py dla 8 i 2 wynik 5 oraz 5 i 5 wynik 5 oraz 0 i 3 wynik 1.5"
TASK="Kamera drga, ogarnij to"
EXPECTED=FILES["Camera.py"].replace(b"x + y",b"x * y")
