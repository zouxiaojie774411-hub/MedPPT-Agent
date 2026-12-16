import unittest
from io import BytesIO
from zipfile import BadZipFile
from medcheck import batches,slides

class Checks(unittest.TestCase):
    def test_split(self):
        self.assertEqual(list(map(len,batches(range(23)))),[10,10,3])
    def test_duplicates(self):
        self.assertEqual(batches(['a','b','a'],1),[['a'],['b']])
    def test_empty(self):
        self.assertEqual(batches([]),[])
    def test_invalid(self):
        with self.assertRaises(ValueError): batches([],0)
    def test_fake(self):
        with self.assertRaises(BadZipFile): slides(BytesIO(b'not pptx'))

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
import sys
from medcheck import plan


def fixture(path, broken=False):
    # Minimal structural fixture, not a presentation for viewing.
    p = 'http://schemas.openxmlformats.org/presentationml/2006/main'
    r = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    with ZipFile(path, 'w') as z:
        z.writestr('[Content_Types].xml', '<Types><Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/></Types>')
        z.writestr('ppt/presentation.xml', f'<p:presentation xmlns:p="{p}" xmlns:r="{r}"><p:sldIdLst><p:sldId r:id="a"/></p:sldIdLst></p:presentation>')
        z.writestr('ppt/_rels/presentation.xml.rels', f'<Relationships><Relationship Id="a" Type="{r}/slide" Target="slides/slide1.xml"/></Relationships>')
        if not broken:
            z.writestr('ppt/slides/slide1.xml', f'<p:sld xmlns:p="{p}"/>')


class OfflineTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.deck = self.root / 'demo.pptx'

    def cli(self, *args):
        return subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('medcheck.py')), *args],
                              capture_output=True, encoding='utf8')

    def test_order_and_duplicates(self):
        for i in range(1, 24):
            (self.root / f'图{i}.PNG').write_bytes(bytes([i]))
        (self.root / '图24.jpg').write_bytes(bytes([2]))
        (self.root / 'skip.txt').write_bytes(b'other')
        result = plan(self.root)
        self.assertEqual(list(map(len,result)), [10,10,3])
        self.assertEqual(result[0][1], ['图2.PNG','图24.jpg'])
        self.assertEqual(result[0][-1], ['图10.PNG'])
        self.assertEqual(len(list(self.root.iterdir())), 25)

    def test_match(self):
        fixture(self.deck)
        self.assertEqual(self.cli(self.deck,'--expect-pages','1').returncode,0)

    def test_mismatch(self):
        fixture(self.deck)
        result = self.cli(self.deck,'--expect-pages','2')
        self.assertEqual(result.returncode,1)
        self.assertIn('实际 1 页',result.stderr)

    def test_broken(self):
        fixture(self.deck,True)
        self.assertEqual(self.cli(self.deck).returncode,1)

    def test_bad_size(self):
        self.assertEqual(self.cli(self.root,'--size','0').returncode,2)

    def test_wrong_mode(self):
        self.assertEqual(self.cli(self.root,'--expect-pages','2').returncode,2)
