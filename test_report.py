import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from queue import Queue
from report import check, demo
from test_medcheck import fixture
from app import worker


class Reports(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_example(self):
        title, text = demo()
        self.assertIn('保留 23 张', title)
        self.assertIn('第 3 批   ·   3 张', text)

    def test_blank(self):
        with self.assertRaises(ValueError):
            check('images', '', '10')

    def test_empty(self):
        self.assertEqual(check('images',str(self.root),'10')[0],'未找到图片')

    def test_duplicate(self):
        for name in ['a.png','b.png']:
            (self.root/name).write_bytes(b'fixture')
        title, body = check('images',str(self.root),'10')
        self.assertIn('重复 1 张',title)
        self.assertIn('重复副本  →  b.png',body)

    def test_counts(self):
        path = self.root/'测试.pptx'
        fixture(path)
        for n, expected in [('', '基础结构检查通过'),('1','页数符合要求'),('2','页数不符')]:
            self.assertEqual(check('pptx',str(path),n)[0],expected)

    def test_input_error(self):
        out = Queue()
        worker(out, ('images',str(self.root),'0'))
        self.assertEqual(out.get_nowait()[0], '请检查输入')

    def test_fake(self):
        path = self.root/'empty.pptx'
        path.touch()
        with self.assertRaises(ValueError):
            check('pptx',str(path),'')
