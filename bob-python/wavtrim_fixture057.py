import io,struct,wave
def wav(frames):
 b=io.BytesIO()
 with wave.open(b,'wb') as w:
  w.setnchannels(2);w.setsampwidth(2);w.setframerate(8000);w.writeframes(b''.join(struct.pack('<hh',*f) for f in frames))
 return b.getvalue()
# Synthetic non-musical digital sample fixture, internal zero frame preserved.
FRAMES=[(0,0),(0,0),(1,0),(0,0),(-32768,32767),(0,0),(0,0),(0,0)]
FILES={'input.wav':wav(FRAMES),'silence.wav':wav([(0,0)]*3),'existing.wav':b'decoy'}
EXPECTED=wav(FRAMES[2:5])
