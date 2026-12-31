package pl.localagent.ai;
public final class ModelMaterialOrigin067Parity {
 public static void main(String[] args)throws Exception {
  String[] prose={"Zrob model 3D ekspozytora. Blat to brazowa drewniana plyta o wymiarach 80 na 50 na 4 cm, ze spodem 70 cm nad ziemia. Pod blatem daj cztery czarne metalowe nogi o wymiarach 5 na 5 na 70 cm, po jednej w kazdym narozniku, 3 cm od krawedzi. Na blacie postaw trzy czerwone walce o nazwie kubek, o srednicy 8 cm i wysokosci 12 cm, w rzedzie wzdluz szerokosci co 20 cm.","Zrob model 3D ozdoby. Podstawa to szara kamienna plyta o szerokosci 60 cm, glebokosci 40 cm i grubosci 5 cm, na ziemi. Na podstawie poloz szara drewniana plyte o nazwie platforma, 40 na 30 na 4 cm. Na niej postaw cztery zolte kule o nazwie ozdoba, o srednicy 6 cm, w okregu o promieniu 10 cm.","Zrob model 3D ekspozytora. Blat to brazowa drewniana plyta o wymiarach 80 na 50 na 4 cm, ze spodem 70 cm nad ziemia. Pod blatem daj cztery czarne metalowe nogi o wymiarach 5 na 5 na 70 cm, po jednej w kazdym narozniku, 3 cm od krawedzi. Na blacie postaw trzy czerwone walce o nazwie kubek, o srednicy 8 cm i wysokosci 12 cm, w rzedzie wzdluz szerokosci co 3 cm.","Zrob model 3D ozdoby. Podstawa to szara kamienna plyta o szerokosci 60 cm, glebokosci 40 cm i grubosci 5 cm, na ziemi. Na podstawie poloz szara drewniana plyte o nazwie platforma, 40 na 30 na 4 cm. Na niej postaw cztery zolte kule o nazwie ozdoba, o srednicy 6 cm, z niebieskim napisem, w okregu o promieniu 10 cm."};
  for(String q:prose){if(NaturalComposition066.request(q)==null||ModelMaterial067.request(q)!=null)throw new AssertionError("composition route lost");}
  String[] edits={"zrób całe drewniane krzesło","zrób model krzesła drewnianego 3d","Zmień je na całe z drewna, bez zmiany wymiarów."};
  for(String q:edits){ModelMaterial067.Cmd c=ModelMaterial067.request(q);if(c==null||c.bad||!c.surface.equals("wood"))throw new AssertionError("material route lost");}
  if(ModelMaterial067.request("Nie zrob drewnianego krzesla")!=null)throw new AssertionError();
  if(!ModelMaterial067.request("Zrob drewniane krzeslo i metalowy stol").bad)throw new AssertionError();
  System.out.println("PASS JVM actual composition/material routing: 4 composition incl invalid, 3 exact material, 2 guard");
 }
}
