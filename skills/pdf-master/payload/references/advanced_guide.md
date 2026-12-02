# PDF处理高级指南

## 技术选型参考

| 任务 | 推荐工具 | 说明 |
|------|----------|------|
| 文本提取 | pdfplumber | 保留布局，中文友好 [citation:3] |
| 表格提取 | pdfplumber | 准确率89%，优于其他库 [citation:6] |
| 合并/拆分 | pypdf | 轻量快速 [citation:1] |
| 表单填写 | pypdf | 支持PDF表单操作 |
| OCR扫描件 | pytesseract + pdf2image | 需单独安装  |

## 性能数据

- pdfplumber表格提取速度：1.5页/秒，内存占用60MB [citation:3]
- pypdf合并操作：200页PDF约0.45秒 [citation:9]
- OCR处理：300DPI扫描件约3-5秒/页

## 常见问题

**Q: 提取表格为空怎么办？**
A: 尝试切换strategy参数（lattice ↔ stream），或确认PDF是否为扫描件 [citation:3]

**Q: 中文PDF提取乱码？**
A: 确保pdfplumber版本最新，或使用OCR模式

**Q: 扫描件OCR不准确？**
A: 提高DPI到300以上，或使用更专业的OCR引擎