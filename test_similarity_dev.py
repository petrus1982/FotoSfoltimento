"""Perceptual similarity, high-resolution input and read-only archive comparisons."""
import tempfile,unittest,hashlib,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageEnhance
from motore import feature,compare,scan,cache_path,dbopen,signature,CROP_FRACTIONS,describe
from archive_compare import exact_archive_report

def image(seed,size=(1600,1200)):
    rng=random.Random(seed);im=Image.new('RGB',size,(110,120,130));d=ImageDraw.Draw(im)
    for i in range(70):
        x=rng.randrange(size[0]);y=rng.randrange(size[1]);w=rng.randrange(20,max(21,size[0]//3));h=rng.randrange(20,max(21,size[1]//3))
        d.ellipse((x,y,x+w,y+h),fill=tuple(rng.randrange(30,235) for _ in range(3)))
    return im

class SimilarityDevTests(unittest.TestCase):
    def test_spatial_and_aspect_gate(self):
        a=feature(image(7));b=list(a);b[4]=[-x for x in a[4]]
        self.assertIsNone(compare(a,b,5))
        b=list(a);b[6]=a[6]+1;self.assertIsNone(compare(a,b,5))
    def test_resize_recompression_and_center_crop(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);im=image(9,(4000,3000));a=root/'original.jpg';b=root/'small.jpg';c=root/'crop.jpg'
            im.save(a,quality=94);ImageEnhance.Brightness(im.resize((1200,900))).enhance(1.05).save(b,quality=75)
            im.crop((400,300,3600,2700)).resize((1600,1200)).save(c,quality=85)
            import json
            aa=describe(a,lambda:None);bb=describe(b,lambda:None);cc=describe(c,lambda:None)
            self.assertEqual(aa[1:3],(4000,3000))
            af,bf,cf=[json.loads(x[4]) for x in (aa,bb,cc)]
            self.assertIsNotNone(compare(af[0],bf[0],5))
            self.assertIsNotNone(compare(af[1+CROP_FRACTIONS.index(.8)],cf[0],5))
    def test_cross_archive_report_current_hash_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);a=base/'a';b=base/'b';a.mkdir();b.mkdir();p=a/'img.png';q=b/'copy.png';image(13,(128,96)).save(p);q.write_bytes(p.read_bytes())
            for root in (a,b):scan(root,cache_path(root,base),lambda:None,lambda *a:None,crops=False)
            report=base/'report.csv';before=(signature(p),signature(q));self.assertEqual(exact_archive_report([a,b],base,report),(1,2,0));self.assertEqual((signature(p),signature(q)),before)
            content=report.read_bytes();self.assertRaises(FileExistsError,exact_archive_report,[a,b],base,report);self.assertEqual(report.read_bytes(),content)
            q.write_bytes(b'changed');self.assertEqual(exact_archive_report([a,b],base,base/'changed.csv'),(0,0,1))
    def test_cancelled_report_no_destination(self):
        from motore import Stop
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);a=base/'a';b=base/'b';a.mkdir();b.mkdir();target=base/'report.csv'
            def stop():raise Stop()
            self.assertRaises(Stop,exact_archive_report,[a,b],base,target,stop);self.assertFalse(target.exists())
