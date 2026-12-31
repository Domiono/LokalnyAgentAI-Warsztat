package pl.localagent.ai;
/** Explicit code intent only, temporary use of verified installed coding model. */
final class CodingProfilePolicy {
    static boolean temporary(String intent,boolean preview,boolean projectSelected){
        return preview&&projectSelected&&("programming".equals(intent)||"diagnosis".equals(intent));
    }
    static boolean explicitCode(String intent,boolean preview){return preview&&("programming".equals(intent)||"diagnosis".equals(intent));}
    static boolean installed(boolean regularFile,long bytes){return installed(ModelProfiles.SEVEN,regularFile,bytes);}
    static boolean installed(ModelProfiles profile,boolean regularFile,long bytes){return regularFile&&profile!=null&&bytes==profile.size;}
    static ModelProfiles choose(long free,boolean four,boolean seven){
        if(four&&fits(ModelProfiles.CODE_FOUR,free))return ModelProfiles.CODE_FOUR;
        if(seven&&fits(ModelProfiles.SEVEN,free))return ModelProfiles.SEVEN;
        return ModelProfiles.CODE_FOUR;
    }
    // No implicit download. Use measured pinned 3B only if stronger
    // installed models do not fit. Preserve legacy three-argument policy.
    static ModelProfiles choose067(long free,boolean four,boolean seven,boolean three){
        ModelProfiles stronger=choose(free,four,seven);
        if((stronger==ModelProfiles.CODE_FOUR&&four||stronger==ModelProfiles.SEVEN&&seven)&&fits(stronger,free))return stronger;
        return three&&fits(ModelProfiles.THREE,free)?ModelProfiles.THREE:stronger;
    }
    static long required067(ModelProfiles profile){
        return profile==ModelProfiles.THREE?Math.max(4L*1024*1024*1024,ModelProfiles.estimatedRam(profile.size)):ModelProfiles.estimatedRam(profile.size);
    }
    static boolean fits(long available){return fits(ModelProfiles.SEVEN,available);}
    static boolean fits(ModelProfiles profile,long available){return profile!=null&&available>=required067(profile);}
}
