import io,struct,wave
def wav(samples):
 b=io.BytesIO()
 with wave.open(b,'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(16000);f.writeframes(struct.pack('<'+'h'*len(samples),*samples))
 return b.getvalue()
VALUES=[0,2000,-10000,5000,10000,-2000,0,0]
FILES={'voice.wav':wav(VALUES),'silence.wav':wav([0,0,0,0]),'existing.wav':wav([200,0])}
