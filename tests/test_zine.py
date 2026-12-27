import sys, unittest, tempfile, json
from datetime import date
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/travel-zine/scripts'))
from photos import scan,source,digest
from zine import validate,build
from pypdf import PdfReader

class LocalTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        self.photos=self.root/'input'
        self.work=self.root/'work'
        self.photos.mkdir()
        self.args=SimpleNamespace(photos=self.photos,out=self.work,work=self.work,
                                  start=date(2024,1,1),end=date(2024,1,3),edition='test',proof=False)
        sample=Image.new('RGB',(800,600),'teal')
        ex=Image.Exif()
        ex[36867]='2024:01:02 10:11:12'
        ex[274]=6
        sample.save(self.photos/'a.jpg',exif=ex)
        self.file=self.photos/'a.jpg'
        self.cover=dict(kind='cover',title='Coast',photos=['P00001'])

    def test_scan_and_guards(self):
        (self.photos/'b.jpg').write_bytes(self.file.read_bytes())
        (self.photos/'broken.jpg').write_bytes(b'bad')
        (self.photos/'other').mkdir()
        Image.new('RGB',(90,60),'red').save(self.photos/'other/IMG_20250203.jpg')
        (self.photos/'movie.mp4').write_bytes(b'not a movie')
        original=Image.open
        with patch('photos.Image.open',wraps=original) as spy:
            scan(self.args)
            self.assertTrue(all(Path(c.args[0]).suffix=='.jpg' for c in spy.call_args_list))
        data={r['id']:r for r in json.loads((self.work/'inventory.json').read_text(encoding='utf8'))}
        self.assertEqual(len(data),4)
        self.assertEqual(data['P00001']['width'],600)
        self.assertEqual(data['P00001']['taken'],'2024-01-02T10:11:12')
        self.assertEqual(data['P00002']['status'],'剔除')
        self.assertFalse(data['P00003']['sha256'])
        self.assertEqual(data['P00004']['scope'],'outside?')
        for sid in list(data)[1:]:
            with self.assertRaises(ValueError):
                validate(dict(pages=[dict(self.cover,photos=[sid])]),data)
        with self.assertRaises(ValueError):
            validate(dict(countries=['France'],pages=[self.cover]),data)
        with self.assertRaises(FileExistsError):
            scan(self.args)
        self.args.out=self.photos/'work'
        with self.assertRaises(ValueError):
            scan(self.args)
        for name in ('../a.jpg','movie.mp4','/absolute.jpg'):
            with self.assertRaises(ValueError):
                source(self.photos,name)

    def test_roundtrip(self):
        before=digest(self.file)
        scan(self.args)
        book={'pages':[self.cover,dict(kind='contents',title='Index'),
             dict(kind='closing',title='Return',toc='Return')]}
        (self.work/'book.json').write_text(json.dumps(book))
        build(self.args)
        dest=self.work/'test'
        self.assertEqual(len(PdfReader(dest/'screen.pdf').pages),3)
        self.assertEqual(len(PdfReader(dest/'spreads.pdf').pages),2)
        self.assertIn('003',PdfReader(dest/'print.pdf').pages[1].extract_text())
        self.assertEqual(digest(self.file),before)
        with Image.open(dest/'screen/media/P00001.jpg') as image:
            self.assertFalse(image.getexif())
        self.args.edition='new'
        self.file.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'Original changed'):
            build(self.args)

if __name__=='__main__':
    unittest.main()
