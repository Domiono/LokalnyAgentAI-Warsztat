import io,struct,wave
def wav(samples,channels=2):
 b=io.BytesIO()
 with wave.open(b,'wb') as f:f.setnchannels(channels);f.setsampwidth(2);f.setframerate(16000);f.writeframes(struct.pack('<'+'h'*len(samples),*samples))
 return b.getvalue()
FILES={'stereo.wav':wav([32767,32767,-32768,-32768,2000,-2000,-2,-1,3,2]),'already.wav':wav([1,0],1),'existing.wav':wav([200,0])}
