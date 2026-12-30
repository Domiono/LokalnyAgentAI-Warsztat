import io,struct,wave
def wav(samples,channels=2):
 b=io.BytesIO()
 with wave.open(b,'wb') as f:f.setnchannels(channels);f.setsampwidth(2);f.setframerate(8000);f.writeframes(struct.pack('<'+'h'*len(samples),*samples))
 return b.getvalue()
FILES={'edge.wav':wav([7000,-7000]*20),'short.wav':wav([7000,-7000]*4),'existing.wav':wav([123,-456]*20)}
v=[0,1000,2000,3000,4000,5000,6000,7000]+[7000]*4+[7000,6000,5000,4000,3000,2000,1000,0]
EXPECTED=wav([x for k in v for x in (k,-k)])
