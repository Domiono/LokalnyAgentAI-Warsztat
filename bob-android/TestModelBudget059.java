package pl.localagent.ai;
public final class TestModelBudget059 {
    static int checks;
    static void ok(boolean b){if(!b)throw new AssertionError("case "+(checks+1));checks++;}
    public static void main(String[] args) {
        long gb=ModelBudget059.GB, gib=ModelBudget059.GIB;
        ok(ModelBudget059.request("Bob, co uruchomię przy 5 GB RAM?").amount==5*gb);
        ok(ModelBudget059.request("Mam 4,25 GiB wolnego RAM-u. ").amount==17*gib/4);
        ok(ModelBudget059.request("Jaki model wybrać na 5GB RAM?").amount==5*gb);
        ok(ModelBudget059.request("Mam 4.5 GB RAM, co się zmieści?").amount==4500000000L);
        ok(ModelBudget059.request("Mam 0 GB RAM").action.equals("invalid"));
        for(String text:new String[]{"Zwolnij RAM innych aplikacji","nie wyłącz lokalnego modelu",
                "porównaj modele 3D","Mam 5 GB dysku","Mam -2 GB RAM"})
            ok(ModelBudget059.request(text)==null);
        ok(ModelBudget059.request("Zwolnij model z RAM").action.equals("release"));
        String simulation=ModelBudget059.summary(5*gb,true,true);
        ok(simulation.contains("5.00 GB (4.66 GiB)"));
        ok(simulation.contains("6.20 GiB, brakuje 1.54 GiB"));
        ok(simulation.contains("Qwen3 4B · rozmowa · ok. 5.40 GiB, brakuje 0.74 GiB"));
        ok(!ModelProfiles.fitsRam(5*gb,ModelProfiles.FOUR.size));
        ok(!simulation.contains("Silnik już pracuje"));
        ok(ModelBudget059.summary(5*gb,false,true).contains("Silnik już pracuje"));
        ok(ModelBudget059.summary(0,false,false).contains("Nie odczytałem"));
        long v=ModelProfiles.estimatedRam(ModelProfiles.CODE_FOUR.size);
        ok(ModelBudget059.summary(v-1,true,false).contains("6.20 GiB, brakuje <0.01"));
        ok(ModelBudget059.summary(v,true,false).contains("6.20 GiB, zapas 0.00"));
        System.out.println("PASS "+checks+" memory policy checks");
    }
}
