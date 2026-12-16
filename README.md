# MedPPT-Agent · 离线资料检查工具

Offline batch planning and basic PPTX checks. Python 3.10+, standard library only.

第一版支持按内容去重、图片分批、PPTX 页数与页面引用检查。暂未接入 AI，不生成课件，也不验证医学内容或视觉效果。

把脚本单独放在本地，使用可信的虚构测试资料。在此目录打开终端执行以下命令。macOS 可将 py 换成 python3。

    py medcheck.py "D:\Demo\images" --size 10
    py medcheck.py "D:\Demo\sample.pptx"
    py -m unittest -v

按文件名排序，仅遍历一层 JPG、JPEG、PNG、WebP，按 SHA-256 去重，输出首个文件名和重复数。输入 23 张不同图片时预期 10、10、3。不会移动或上传文件。请勿提交数据或包含敏感文件名的终端截图。

PPTX 检查限常规 OOXML，最多 5000 个条目，解压总量 256 MiB，单个解析 XML 8 MiB。不打开 Office，不提供安全扫描或完整兼容性保证。失败退出码为 1。

欢迎用合成样本报告可复现的问题。沿用仓库根目录 MIT 许可。
