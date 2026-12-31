package pl.localagent.ai;
/** Bounded local compute policy shared by material and source-import paths. */
final class HeavyLocalWork068 {
 static boolean largeMaterial(int resolution){return resolution==1024;}
 static boolean largeImport(int resolution,int width,int height){return largeMaterial(resolution)||(long)width*height>=1024L*1024;}
}
