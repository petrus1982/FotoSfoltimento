package it.pietromorena.fotosfoltimento.mobile;
import java.util.*;

/** Local, deterministic matching, no Android dependencies. */
public final class Matcher {
    public static final class Photo {
        public final String uri, name, folder, digest;
        public final long size, hash;
        public final boolean visual;
        public Photo(String uri,String name,String folder,long size,String digest,long hash,boolean visual){
            this.uri=uri;this.name=name;this.folder=folder;this.size=size;this.digest=digest;this.hash=hash;this.visual=visual;
        }
    }
    public static final class Group {
        public final List<Photo> photos=new ArrayList<>();
        Group(Photo p){photos.add(p);}
    }
    public static final class Result {
        public final List<Group> exact=new ArrayList<>(), similar=new ArrayList<>();
    }
    public static long differenceHash(int[] gray){
        if(gray.length!=72) throw new IllegalArgumentException("9x8 pixels required");
        long h=0; for(int y=0;y<8;y++)for(int x=0;x<8;x++) h=(h<<1)|(gray[y*9+x]>gray[y*9+x+1]?1L:0L); return h;
    }
    public static Result match(List<Photo> input) {return match(input,6);}
    public static Result match(List<Photo> input,int threshold){
        if(threshold<0||threshold>6)throw new IllegalArgumentException();
        Result result=new Result();
        Map<String,Group> identical=new LinkedHashMap<>(); List<Photo> unique=new ArrayList<>();
        for(Photo p: input){
            if(p.digest==null){unique.add(p);continue;}
            Group g=identical.get(p.digest); if(g==null){g=new Group(p); identical.put(p.digest,g);unique.add(p);}else g.photos.add(p);
        }
        for(Group g:identical.values())if(g.photos.size()>1)result.exact.add(g);
        // Seven disjoint bands: any pair differing in <=6 bits shares at least one band.
        List<Map<Integer,List<Group>>> index=new ArrayList<>();for(int i=0;i<7;i++)index.add(new HashMap<>());
        List<Group> groups=new ArrayList<>();
        for(Photo p:unique){
            if(Thread.currentThread().isInterrupted())throw new java.util.concurrent.CancellationException();
            if(!p.visual)continue;
            Set<Group> seen=Collections.newSetFromMap(new IdentityHashMap<>()); Group best=null;int dist=threshold+1;
            for(int i=0;i<7;i++){
                int key=band(p.hash,i);List<Group> bucket=index.get(i).get(key);if(bucket==null)continue;
                for(Group g:bucket)if(seen.add(g)){int d=Long.bitCount(p.hash^g.photos.get(0).hash);if(d<dist){best=g;dist=d;}}
                if(dist==0)break;
            }
            if(best!=null){best.photos.add(p);}else{Group g=new Group(p);groups.add(g);for(int i=0;i<7;i++)index.get(i).computeIfAbsent(band(p.hash,i),k->new ArrayList<>()).add(g);}
        }
        for(Group g:groups)if(g.photos.size()>1)result.similar.add(g);return result;
    }
    private static int band(long h,int i){return (int)((h >>> (i*9)) & (i==6?1023:511));}
}
