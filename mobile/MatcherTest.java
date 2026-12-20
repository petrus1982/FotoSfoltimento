import it.pietromorena.fotosfoltimento.mobile.Matcher;
import java.util.*;
public class MatcherTest {
 static Matcher.Photo p(String n,String d,long h,boolean v){return new Matcher.Photo(n,n,"Test",1,d,h,v);}
 static void check(boolean test,String msg){if(!test)throw new AssertionError(msg);System.out.println("PASS: "+msg);}
 public static void main(String[] args){
  int[] pixels=new int[72];for(int y=0;y<8;y++)for(int x=0;x<9;x++)pixels[y*9+x]=9-x;
  check(Matcher.differenceHash(pixels)==-1L,"dHash descending pixels");Arrays.fill(pixels,128);check(Matcher.differenceHash(pixels)==0,"dHash uniform pixels");
  Matcher.Result r=Matcher.match(Arrays.asList(p("keep","abc",0,true),p("copy","abc",0,true),p("similar","def",63,true),p("unrelated","ghi",-1,true),p("bad",null,0,false)));
  check(r.exact.size()==1&&r.exact.get(0).photos.size()==2,"exact duplicate group");check(r.exact.get(0).photos.get(0).uri.equals("keep"),"protected representative is first");
  check(r.similar.size()==1&&r.similar.get(0).photos.size()==2,"similarity at distance 6; exact copies excluded from visual groups");
  check(Matcher.match(Arrays.asList(p("a","a",0,true),p("b","b",127,true))).similar.isEmpty(),"distance 7 rejected");
  check(Matcher.match(Arrays.asList(p("a",null,0,false),p("b",null,0,false))).exact.isEmpty(),"unreadable inputs not exact matches");
  check(Matcher.match(Collections.emptyList()).exact.isEmpty(),"empty gallery");
  ArrayList<Matcher.Photo> large=new ArrayList<>();Random random=new Random(2026);for(int i=0;i<30000;i++)large.add(p("p"+i,"d"+i,random.nextLong(),true));large.add(p("duplicate","d7",large.get(7).hash,true));
  check(Matcher.match(large).exact.size()==1,"30,001 synthetic records; exact match found");
 }
}
