package pl.localagent.ai;
import java.util.Random;
import java.util.regex.Pattern;

/** Captures the cost of a long punctuation sequence with a non-punctuation suffix. */
public final class TestCommandTail059 {
    static final String[] SETS={"[ .!?]","[ .?!]","[ ?!.]","[?]","[ ?!]","[!?]","[?!]","[!?.]","[.!?]","[.]"};
    static long run(Pattern p,String sample,int n){
        long start=System.nanoTime();
        for(int i=0;i<n;++i)if(!sample.equals(p.matcher(sample).replaceFirst("")))throw new AssertionError();
        return System.nanoTime()-start;
    }
    public static void main(String[] args){
        Random rng=new Random(8633);
        int n=0;
        String alphabet=" ?!.... ?!\tAĄ7🐟\r\n";
        for(String set:SETS){
            Pattern old=Pattern.compile(set+"+$"),next=Pattern.compile("(?<!"+set+")"+set+"+$");
            for(int i=0;i<128;i++){
                StringBuilder value=new StringBuilder();
                for(int j=0;j<i%40;j++){
                    int cp=alphabet.codePointAt(rng.nextInt(alphabet.length()));
                    if(cp<0xdc00||cp>0xdfff)value.appendCodePoint(cp);
                }
                for(int j=0;j<i%15;++j)value.append(set.charAt(1+rng.nextInt(set.length()-2)));
                String input=value.toString()+new String[]{"","\n","\r","\r\n","\u2028","A"," 😃"," \t","!"}[i%9];
                if(!old.matcher(input).replaceFirst("").equals(next.matcher(input).replaceFirst(""))||
                   !old.matcher(input).replaceAll("").equals(next.matcher(input).replaceAll("")))
                    throw new AssertionError(set+" "+i);
                n+=2;
            }
        }
        int width=args.length==0?800:7900;
        StringBuilder text=new StringBuilder(width+1);
        for(int i=0;i<width;++i)text.append('?');
        String sample=text.append('x').toString();
        Pattern old=Pattern.compile("[ .!?]+$"),next=Pattern.compile("(?<![ .!?])[ .!?]+$");
        run(old,"?x",100);run(next,"?x",100);
        long first=run(old,sample,1),second=run(next,sample,10)/10;
        System.out.println("PASS punctuation equivalence "+n+" width "+width+" ns per old "+first+" bounded "+second);
    }
}
