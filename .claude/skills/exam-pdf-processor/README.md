# 公务员考试PDF真题处理技能

一个专门用于处理公务员/事业编考试真题PDF试卷的Claude技能，提供从PDF解析到成绩分析的完整工作流程。

## 功能特点

### 核心功能
1. **PDF智能解析**：自动识别和提取PDF中的题目内容
2. **模块自动划分**：按常识判断、政治理论、数量关系等模块分类
3. **题目结构化**：将题目转换为标准化的JSON格式
4. **AI辅助分析**：智能识别题目类型和知识点
5. **答题批改**：自动批改答案并计算成绩
6. **成绩分析**：生成详细的分析报告和改进建议

### 技术特色
- 支持中文PDF处理，优化公务员考试格式
- 使用AI进行题目分类和知识点识别
- 生成可编辑的JSON文件，支持离线答题
- 模块化设计，易于扩展和维护

## 快速开始

### 安装依赖
```bash
pip install pdfplumber pandas jinja2
```

### 基本使用流程

#### 1. 解析PDF文件
```bash
python scripts/pdf_parser.py --input pdf/考试真题.pdf --output data/
```

#### 2. 填写答案
编辑生成的JSON文件，在`user_answer`字段填写你的答案：
```json
{
  "user_answer": "A",
  "notes": "我的解题思路..."
}
```

#### 3. 批改答案
```bash
python scripts/answer_checker.py --exam data/exam_data.json --answers data/user_answers.json
```

#### 4. 生成报告
```bash
python scripts/report_generator.py --results data/checking_results.json --name "你的姓名"
```

## 文件结构

```
exam-pdf-processor/
├── SKILL.md                    # 技能主文档
├── README.md                   # 本文件
├── scripts/                    # 核心脚本
│   ├── pdf_parser.py          # PDF解析
│   ├── answer_checker.py      # 答案批改
│   ├── report_generator.py    # 报告生成
│   ├── utils.py               # 工具函数
│   └── test_pdf_parser.py     # 测试脚本
├── templates/                  # 模板文件
│   ├── question_template.json # 题目JSON模板
│   └── report_template.md     # 报告模板
├── examples/                   # 示例文件
│   ├── demo_usage.py          # 使用演示
│   └── sample_output/         # 示例输出
└── requirements.txt           # 依赖列表
```

## 详细使用指南

### 1. PDF解析

#### 支持的PDF格式
- 模块标题格式：`第一部分 常识判断`、`第一模块 政治理论`
- 题目编号格式：`一、`、`二、`（中文数字）
- 选项格式：`A. 选项内容 B. 选项内容`

#### 解析选项
```bash
# 基本用法
python scripts/pdf_parser.py --input pdf/真题.pdf

# 指定输出目录和文件名
python scripts/pdf_parser.py --input pdf/真题.pdf --output my_data --json exam.json

# 输出示例：
# 考试数据: my_data/exam.json
# 答案模板: my_data/sample_answers.json
```

### 2. 答题和批改

#### 填写答案
1. 打开生成的JSON文件
2. 在每个题目的`user_answer`字段填写答案（A/B/C/D）
3. 可选：在`notes`字段添加解题思路

#### 批改答案
```bash
# 基本用法
python scripts/answer_checker.py --exam exam_data.json

# 指定答案文件
python scripts/answer_checker.py --exam exam_data.json --answers my_answers.json

# 生成摘要
python scripts/answer_checker.py --exam exam_data.json --summary
```

### 3. 报告生成

#### 生成分析报告
```bash
# 基本用法
python scripts/report_generator.py --results checking_results.json

# 指定考生姓名和输出文件
python scripts/report_generator.py --results checking_results.json --name "张三" --output report.md

# 使用自定义模板
python scripts/report_generator.py --results checking_results.json --template templates/report_template.md
```

#### 报告内容
- 总体统计（正确率、得分、用时）
- 各模块表现分析
- 知识点掌握情况
- 错题分析和改进建议
- 学习计划和考试技巧

## 高级功能

### 自定义配置

#### 修改模块识别规则
编辑`scripts/pdf_parser.py`中的`MODULE_KEYWORDS`字典，添加或修改模块关键词。

#### 自定义报告模板
修改`templates/report_template.md`文件，使用Jinja2模板语法定制报告格式。

### 批量处理

#### 处理多个PDF文件
```bash
#!/bin/bash
for pdf in pdfs/*.pdf; do
    python scripts/pdf_parser.py --input "$pdf" --output "data/$(basename "$pdf" .pdf)"
done
```

#### 批量批改
```bash
#!/bin/bash
for exam in data/*/exam_data.json; do
    dir=$(dirname "$exam")
    python scripts/answer_checker.py --exam "$exam" --answers "$dir/user_answers.json"
done
```

## 故障排除

### 常见问题

#### 1. PDF解析失败
- **问题**：无法读取PDF文件
- **解决**：检查PDF文件是否损坏，确保使用标准PDF格式

#### 2. 中文显示乱码
- **问题**：提取的文本显示乱码
- **解决**：确保系统支持UTF-8编码，检查PDF字体嵌入

#### 3. 模块识别不准确
- **问题**：无法正确识别模块标题
- **解决**：手动调整模块识别规则，或提供反馈改进算法

#### 4. 依赖安装失败
- **问题**：无法安装pdfplumber等依赖
- **解决**：使用虚拟环境，确保Python版本>=3.8

### 获取帮助
1. 查看错误日志和堆栈跟踪
2. 检查示例文件了解正确格式
3. 提供具体的PDF文件示例
4. 描述期望的输出格式

## 开发指南

### 扩展功能

#### 添加新的题目类型
1. 在`scripts/pdf_parser.py`的`QUESTION_TYPE_KEYWORDS`中添加关键词
2. 在`scripts/answer_checker.py`中添加相应的分析逻辑

#### 支持新的考试格式
1. 修改模块识别规则
2. 调整题目提取逻辑
3. 更新JSON数据结构

### 测试
```bash
# 运行所有测试
python scripts/test_pdf_parser.py

# 单独测试PDF解析
python -c "from scripts.pdf_parser import PDFExamParser; parser = PDFExamParser('test.pdf')"

# 测试答案批改
python -c "from scripts.answer_checker import AnswerChecker; checker = AnswerChecker('exam.json')"
```

## 版本历史

### v1.0.0 (2024-04-22)
- 初始版本发布
- 支持基本PDF解析和题目提取
- 实现答案批改和成绩分析
- 生成Markdown格式分析报告
- 提供完整的示例和文档

## 注意事项

1. **版权问题**：仅处理合法获得的考试真题
2. **数据安全**：妥善保管包含个人答题记录的文件
3. **准确性**：AI分析结果仅供参考，需结合实际情况判断
4. **性能**：大文件处理可能需要较长时间和较多内存

## 技术支持

如有问题或建议，请提供：
1. 具体的PDF文件示例
2. 期望的输出格式
3. 遇到的错误信息
4. 系统环境信息

---

**提示**：使用本技能前，建议先备份原始PDF文件。处理过程中生成的中间文件可以定期清理以节省空间。

## 许可证

本项目仅供学习和研究使用，请遵守相关法律法规。