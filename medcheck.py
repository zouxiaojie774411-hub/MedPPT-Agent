"""Offline checks for trusted local files. No network or file extraction."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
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

if __name__=='__main__':
    parser = argparse.ArgumentParser(description='离线图片分批及 PPTX 基础结构检查')
    parser.add_argument('path',type=Path)
    parser.add_argument('--size',type=int,default=10)
    args=parser.parse_args()
    try:
        if args.path.is_dir():
            groups={}
            for f in sorted(args.path.iterdir()):
                if f.is_file() and not f.is_symlink() and f.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}:
                    groups.setdefault(digest(f),[]).append(f.name)
            print('去重后图片数',len(groups))
            for i,group in enumerate(batches(groups,args.size),1):
                print('第',i,'批',len(group),'张')
                for key in group:
                    print(' ',groups[key][0], '重复数',len(groups[key])-1)
        else:
            print('基础结构检查通过，页数', slides(args.path))
    except Exception as exc:
        parser.exit(1,'无法检查，请核对路径、格式及文件完整性。'+type(exc).__name__+'\n')
