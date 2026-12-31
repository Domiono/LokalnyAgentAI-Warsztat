package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.security.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class TextureQuilt066 {
 static final String BAD="Nie utworzyłem większej tekstury. Wymagam nieprzezroczystej próbki PNG RGB/RGBA 8-bit 64–256 px na bok i większego rozmiaru 128, 256 lub 512 px. Oryginał bez zmian.";
 static final int P=48,STEP=32,CAND=12;
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:utwórz|utworz|zbuduj|wygeneruj)\\s+wi[ęe]ksz[ąa]\\s+tekstur[ęe]\\s+z\\s+pr[óo]bki\\s+PNG\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+rozmiar\\s+(128|256|512)\\s*px[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int u(byte b){return b&255;}
 static class RandomState{long state;RandomState(long s){state=s;}int next(int n){state=(1664525L*state+1013904223L)&0xffffffffL;return (int)(((state>>8)*n)>>24);}}
 static int color(byte[] a,int i){return u(a[i])*65536+u(a[i+1])*256+u(a[i+2]);}
 static class Result{byte[] archive,png;String answer;}
 static Result build(byte[] raw,int N)throws Exception{
  PngAlpha056.Decoded g=PngAlpha056.decode(raw);int w=g.w,h=g.h;need((g.ch==3||g.ch==4)&&g.opaque==w*h&&w>=64&&w<=256&&h>=64&&h<=256&&(N==128||N==256||N==512)&&N>Math.max(w,h));
  byte[] src=new byte[w*h*3];for(int i=0;i<w*h;i++)System.arraycopy(g.pixels,i*g.ch,src,i*3,3);
  byte[] out=new byte[N*N*3],filled=new byte[N*N],direct=new byte[N*N];byte[] digest=MessageDigest.getInstance("SHA-256").digest(src);long seed=0;for(int i=0;i<4;i++)seed=seed*256+u(digest[i]);RandomState rng=new RandomState(seed);
  JSONArray origins=new JSONArray();
  for(int oy=0;oy<N;oy+=STEP)for(int ox=0;ox<N;ox+=STEP){
   long best=Long.MAX_VALUE;int bx=0,by=0;
   for(int a=0;a<CAND;a++){int sx=rng.next(w-P+1),sy=rng.next(h-P+1);long score=0;
    for(int y=0;y<P;y+=4){int row=((oy+y)%N)*N,sr=((sy+y)*w+sx)*3;for(int x=0;x<P;x+=4){int d=row+(ox+x)%N;if(filled[d]!=0){int j=d*3,k=sr+x*3;for(int c=0;c<3;c++){int v=u(out[j+c])-u(src[k+c]);score+=v*v;}}}}
    if(score<best){best=score;bx=sx;by=sy;}}
   origins.put(new JSONArray().put(bx).put(by));
   for(int y=0;y<P;y++){int row=((oy+y)%N)*N,sr=((by+y)*w+bx)*3;for(int x=0;x<P;x++){int d=row+(ox+x)%N,j=d*3,k=sr+x*3;
    if(filled[d]==0){System.arraycopy(src,k,out,j,3);filled[d]=1;direct[d]=1;}
    else{int a=Math.min(16,Math.min(Math.min(x+1,y+1),Math.min(P-x,P-y)));direct[d]=(byte)(a==16?1:0);for(int c=0;c<3;c++)out[j+c]=(byte)((u(out[j+c])*(16-a)+u(src[k+c])*a+8)/16);}
   }}
  }
  for(byte b:filled)need(b!=0);
  for(int axis=0;axis<2;axis++)for(int i=0;i<N;i++)for(int j=0;j<4;j++){
   int a=(axis==0?i*N+j:j*N+i)*3,b=(axis==0?i*N+N-1-j:(N-1-j)*N+i)*3;direct[a/3]=direct[b/3]=0;
   for(int c=0;c<3;c++){int v=u(out[a+c]),t=u(out[b+c]),m=(v+t+1)/2;out[a+c]=(byte)((m*(4-j)+v*j+2)/4);out[b+c]=(byte)((m*(4-j)+t*j+2)/4);}
  }
  Set<Integer> palette=new HashSet<>();for(int i=0;i<src.length;i+=3)palette.add(color(src,i));int retained=0,pure=0,seam=0;for(int i=0;i<out.length;i+=3)if(palette.contains(color(out,i)))retained++;for(byte b:direct)pure+=b;
  for(int i=0;i<N;i++)for(int c=0;c<3;c++){seam=Math.max(seam,Math.abs(u(out[i*N*3+c])-u(out[(i*N+N-1)*3+c])));seam=Math.max(seam,Math.abs(u(out[i*3+c])-u(out[((N-1)*N+i)*3+c])));}
  need(seam==0);Result r=new Result();r.png=GlbTextureReduce065.png(N,N,3,out);JSONObject report=new JSONObject().put("source_pixels",new JSONArray().put(w).put(h)).put("target_pixels",new JSONArray().put(N).put(N)).put("seed",seed).put("patch",P).put("stride",STEP).put("candidates",CAND).put("patch_origins",origins).put("source_palette_match_count",retained).put("direct_patch_texel_count",pure).put("opposite_edge_max_difference",seam).put("source_sha256",ArtifactPhoto.sha(raw)).put("notes","Patch sampling with overlap error matching, weighted blends, 4px paired-edge blend. RGB only; actual source texels retained where not blended. No invented lighting/normal/roughness or guarantee invisible seams.");
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"basecolor.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
  r.archive=bytes.toByteArray();r.answer="Utworzyłem większą teksturę z próbki "+w+" × "+h+" → "+N+" × "+N+" px, składając "+origins.length()+" wycinków dopasowanych w miejscach nakładania. Bez prostego rozciągnięcia obrazu. Przeciwległe krawędzie pikselowo zgodne; część pikseli połączono łagodnie. To mapa koloru, nie komplet PBR. Oryginał bez zmian. Pobierz ZIP.";return r;
 }
}
