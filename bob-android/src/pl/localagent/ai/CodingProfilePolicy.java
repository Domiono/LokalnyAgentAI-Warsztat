package pl.localagent.ai;
/** Explicit code intent only, temporary use of verified installed 7B. */
final class CodingProfilePolicy {
    static boolean temporary(String intent,boolean preview,boolean projectSelected){
        return preview&&projectSelected&&("programming".equals(intent)||"diagnosis".equals(intent));
    }
    static boolean explicitCode(String intent,boolean preview){return preview&&("programming".equals(intent)||"diagnosis".equals(intent));}
    static boolean installed(boolean regularFile,long bytes){return regularFile&&bytes==ModelProfiles.SEVEN.size;}
    static boolean fits(long available){return ModelProfiles.fitsRam(available,ModelProfiles.SEVEN.size);}
}
