# MedPPT-Agent · 离线资料检查工具

## 0.3.0 桌面试用版

Windows 请先解压全部文件，安装带 Tcl/Tk 的 Python 3.10 或更高版本，再双击 Start.cmd。无需 API 密钥。macOS 和 Linux 可在有桌面环境和 Tk 的情况下运行 python3 app.py。

1. 点「查看分批示例」。示例为预设清单，无需导入文件。24 张中有 1 张重复，保留 23 张，分为 10、10、3 张。
2. 选「图片分批与去重」，选择本地测试文件夹，填每批张数，点「开始检查」。只列清单，不会改动源文件。
3. 选「PPTX 页数核对」，选择可信的 .pptx，按需填目标页数，再点「开始检查」。切换模式会清空结果，请先保存需要的报告。
4. 可选「导出 TXT 报告」，使用新文件名。报告包含文件名，仅保存在受控位置。请勿上传报告或任何真实病例。

## Desktop preview

Extract all files. Use Python 3.10+ with Tk. On Windows, double-click Start.cmd. On macOS/Linux, run python3 app.py in a graphical session. The Chinese desktop UI provides a synthetic example, batch planning, page-count checks and optional local TXT export. Reports include filenames. Choose a new file name to avoid overwriting a report. CLI instructions below.

## 命令行

为医护课件制作整理截图、核对页数。Python 3.10+，只用标准库。下方有英文说明。  
Offline screenshot planning and PPTX checks for medical and nursing presentations. English instructions below.

## 快速开始

下载源代码并解压。在包含 medcheck.py 的文件夹打开终端。Windows 使用 py，macOS 和 Linux 使用 python3。命令中的路径请换成自己的测试路径。

先运行内置测试，无需客户资料。

    py -m unittest -v

按每批 10 张列出图片清单。

    py medcheck.py "D:\Demo\images" --size 10

例如目录中有截图1至截图24，截图24与截图2内容完全相同。此时程序列出 10、10、3 三批，截图24标在截图2下面。只输出清单，不移动、删除或上传文件。

检查 PPTX 是否符合 20 页的要求。

    py medcheck.py "D:\Demo\sample.pptx" --expect-pages 20

若实际为 18 页，程序会提示“页数不符，要求 20 页，实际 18 页”。总数包含隐藏页及封面。省略 --expect-pages 可只查结构和页数。

## 适用范围

- 仅读取当前目录中的 JPG、JPEG、PNG、WebP，按文件名中的数字排序，跳过子目录和符号链接。根据扩展名筛选，按 SHA-256 对比文件内容，不识别裁剪、压缩后的近似图。
- PPTX 检查常规 OOXML 文件的主文档、页面列表及引用。最多 5000 个条目，解压总量 256 MiB，单个解析 XML 8 MiB。仅使用可信文件。
- 无 AI 服务、临床审核、课件生成、视觉排版检查或恶意文件扫描。终端会显示文件名。请勿公开患者资料、客户文件或含身份信息的日志。

## English quick start

Run from the extracted source directory with Python 3.10 or newer. No external packages required. The CLI prints Chinese messages.

    python3 -m unittest -v
    python3 medcheck.py ./images --size 10
    python3 medcheck.py ./sample.pptx --expect-pages 20

The planner groups byte-identical images by SHA-256, lists duplicate names and sorts numbered filenames naturally. It scans one directory level for JPG, JPEG, PNG and WebP files. It does not move, delete or upload files.

The PPTX checker counts slide references, including hidden slides. Omit --expect-pages to skip the target count check. Exit codes are 0 for success, 1 for a failed check or page mismatch and 2 for invalid arguments.

Use trusted inputs only. Basic structural checks cannot verify layout, medical accuracy or file safety. Report issues with synthetic examples only. Do not share sensitive filenames or clinical records.

## License

MIT · See LICENSE in the repository.
