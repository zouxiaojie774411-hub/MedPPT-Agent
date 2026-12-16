"""Offline checks for trusted local files. No network or file extraction."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, BadZipFile
import zlib
from xml.etree import ElementTree as ET
from posixpath import normpath

def batches(items, size=10):
    if size < 1:
        raise ValueError("批次大小必须为正")
    unique = list(dict.fromkeys(items))
    return [unique[i:i+size] for i in range(0, len(unique), size)]

def digest(path):
    h = sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(65536), b''):
            h.update(block)
    return h.hexdigest()

def slides(path):
    p = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
    r = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
    with ZipFile(path) as z:
        names = z.namelist()
        if (len(set(names)) != len(names) or len(names)>5000 or
            sum(f.file_size for f in z.infolist()) > 256*1024**2 or
            any('vbaproject' in n.lower() for n in names) or z.testzip()):
            raise ValueError('文件超限、含宏或损坏')
        def xml(name):
            data = z.read(name)
            if len(data)>8*1024**2 or b'<!DOCTYPE' in data.upper():
                raise ValueError('XML 超限或含 DTD')
            return ET.fromstring(data)
        types = xml('[Content_Types].xml')
        if not any(e.get('PartName')=='/ppt/presentation.xml' and
                   e.get('ContentType')=='application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml' for e in types):
            raise ValueError('缺少演示文稿类型声明')
        main = xml('ppt/presentation.xml')
        rels = {e.get('Id'): e for e in xml('ppt/_rels/presentation.xml.rels')}
        seen = set()
        for item in main.findall(p+'sldIdLst/'+p+'sldId'):
            rel = rels[item.attrib[r+'id']]
            name = normpath('/ppt/'+rel.attrib['Target']) if not rel.attrib['Target'].startswith('/') else normpath(rel.attrib['Target'])
            if (not rel.attrib['Type'].endswith('/slide') or rel.get('TargetMode')=='External'
                or not name.startswith('/ppt/slides/') or name in seen or xml(name[1:]).tag!=p+'sld'):
                raise ValueError('幻灯片引用异常')
            seen.add(name)
        if not seen or main.tag!=p+'presentation':
            raise ValueError('无有效页面')
        return len(seen)


def plan(folder, size=10):
    import re

    def order(path):
        parts = re.split(r'([0-9]+)', path.name.casefold())
        return [int(s) if i % 2 else s for i, s in enumerate(parts)], path.name

    groups = {}
    for file in sorted(folder.iterdir(), key=order):
        if (not file.is_symlink() and file.is_file()
                and file.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp'}):
            groups.setdefault(digest(file), []).append(file.name)
    return [[groups[key] for key in batch] for batch in batches(groups, size)]


def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError('请输入正整数')
    return n


def main():
    parser = argparse.ArgumentParser(description='离线图片分批及 PPTX 页数核对')
    parser.add_argument('path', type=Path)
    parser.add_argument('--size', type=positive, help='每批图片数，默认 10')
    parser.add_argument('--expect-pages', type=positive, help='要求的 PPTX 总页数')
    args = parser.parse_args()
    try:
        if args.path.is_dir():
            if args.expect_pages:
                parser.error('--expect-pages 仅适用于 PPTX 文件')
            groups = plan(args.path, args.size or 10)
            unique = sum(map(len, groups))
            total = sum(len(names) for group in groups for names in group)
            print(f'共 {total} 张，重复 {total-unique} 张，去重后 {unique} 张')
            for i, group in enumerate(groups, 1):
                print(f'第 {i} 批 · {len(group)} 张')
                for names in group:
                    print('  ' + names[0])
                    for duplicate in names[1:]:
                        print('    同内容文件 → ' + duplicate)
        else:
            if args.size:
                parser.error('--size 仅适用于图片目录')
            actual = slides(args.path)
            print('基础结构检查通过，页数', actual)
            if args.expect_pages and actual != args.expect_pages:
                parser.exit(1, f'页数不符，要求 {args.expect_pages} 页，实际 {actual} 页。\n')
            if args.expect_pages:
                print('页数符合要求')
    except (OSError, ValueError, KeyError, RuntimeError, ET.ParseError, BadZipFile, EOFError, zlib.error) as exc:
        parser.exit(1, '检查失败，请核对文件路径、权限和格式。' + type(exc).__name__ + '\n')


if __name__ == '__main__':
    main()
