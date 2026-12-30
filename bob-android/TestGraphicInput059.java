package pl.localagent.ai;

import java.util.Arrays;

/** Exercise trailing punctuation and a long internal run without relying on fixed timeouts. */
public final class TestGraphicInput059 {
    private static void ensure(boolean ok,String name){if(!ok)throw new AssertionError(name);}

    private static String marks() {
        char[] chars=new char[7900];
        Arrays.fill(chars,'?');
        return new String(chars);
    }

    private static void reject(String text) {
        ensure(SketchEdit059.request(text)==null,"edit");
        ensure(SketchHistory059.request(text)==null,"history");
        ensure(SketchMaterial059.request(text)==null,"material extraction");
        ensure(PbrTransfer059.request(text)==null,"transfer");
        ensure(MaterialChat059.change(text)==null,"material revision");
        ensure(RecipeImport059.request(text)==null,"import");
    }

    public static void main(String[] args) {
        String run=marks(),filename="Mapy/Blat V1.2.json";
        reject("To jest pytanie? Nie zmieniaj szkicu 3D.");
        long start=System.nanoTime();
        reject(run+"x");
        reject("Przygotuj render szkicu 3D z PBR"+run+"x");
        ensure((filename+run+"x").equals(RecipeImport059.request("Wczytaj receptę 3D z pliku "+filename+run+"x")),"internal");
        long elapsed=(System.nanoTime()-start)/1000000;
        for(String suffix:new String[]{"", ". ", " ? !. ", run}) {
            ensure(Arrays.equals(SketchEdit059.request("Ustaw szerokość szkicu 3D na 1,75 m"+suffix),
                    new String[]{"szerokosc","1,75 m"}),"decimal");
            ensure("undo".equals(SketchHistory059.request("Cofnij zmianę szkicu 3D"+suffix)),"undo");
            ensure(Arrays.equals(SketchMaterial059.request("Przygotuj teksturę PBR dla szkicu 3D"+suffix),
                    new String[]{"1",""}),"surface");
            ensure("".equals(PbrTransfer059.request("Przygotuj render szkicu 3D z PBR"+suffix)),"PBR");
            ensure(Arrays.equals(MaterialChat059.change("Ustaw szorstkość ostatniego materiału PBR na 0,35"+suffix),
                    new String[]{"roughness","0,35"}),"roughness");
        }
        ensure(filename.equals(RecipeImport059.request("Wczytaj receptę 3D z pliku "+filename+".!?")),"extension");
        ensure(filename.equals(RecipeImport059.request("Wczytaj receptę 3D z pliku "+filename+run)),"trailing");
        System.out.println("PASS: punctuation, 6 graphic command parsers, long internal runs "+elapsed+" ms");
    }
}
