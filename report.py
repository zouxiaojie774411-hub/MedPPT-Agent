"""Display-independent presentation of offline checks."""
from pathlib import Path
from medcheck import plan, slides, batches


def images(groups):
    count = sum(map(len, groups))
    if not count:
        return '未找到图片', '请选择直接存放 JPG、JPEG、PNG 或 WebP 图片的文件夹。'
    total = sum(len(names) for batch in groups for names in batch)
    lines = []
    for i, group in enumerate(groups, 1):
        lines.append(f'第 {i} 批   ·   {len(group)} 张')
        for names in group:
            lines.append('    ' + names[0])
            lines.extend('        重复副本  →  ' + name for name in names[1:])
        lines.append('')
    return f'共 {total} 张    重复 {total-count} 张    保留 {count} 张    分为 {len(groups)} 批', '\n'.join(lines)


def demo():
    groups = [[[f'截图{i}.png'] for i in group] for group in batches(range(1,24))]
    groups[0][1].append('截图24.png')
    title, body = images(groups)
    return '示例  ·  ' + title, '虚构清单，未读取文件。截图24 与截图2 内容相同。\n\n' + body


def check(mode, source, value):
    if not source.strip():
        raise ValueError('请先选择文件夹或文稿。')
    path = Path(source)
    value = value.strip()
    if not value and mode == 'pptx':
        number = None
    elif value.isdecimal() and len(value)<=7 and int(value)>0:
        number = int(value)
    else:
        raise ValueError('请输入 1 至 9999999 之间的整数。')
    if mode == 'images':
        if not path.is_dir():
            raise ValueError('找不到所选文件夹。')
        return images(plan(path, number))
    if mode != 'pptx' or path.suffix.lower() != '.pptx' or not path.is_file():
        raise ValueError('请选择一个 .pptx 文件。')
    try:
        actual = slides(path)
    except Exception as exc:
        raise ValueError('无法完成结构检查，请核对格式、文件大小或页面引用。') from exc
    status = '基础结构检查通过' if number is None else ('页数符合要求' if actual == number else '页数不符')
    lines = [path.name, '', f'实际页数    {actual}']
    if number:
        lines.append(f'要求页数    {number}')
        if actual != number:
            lines.append(('还差' if actual < number else '超出') + f' {abs(actual-number)} 页')
    lines.extend(['', '统计包含封面及隐藏页。未检查排版和医学内容。'])
    return status, '\n'.join(lines)
