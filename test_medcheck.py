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
