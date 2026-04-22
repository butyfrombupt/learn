#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF解析脚本 - 公务员考试真题PDF处理工具
主要功能：解析PDF文件，提取文本和图片，识别模块和题目
"""

import os
import sys
import json
import re
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

try:
    import pdfplumber
    import pandas as pd
    from PIL import Image
except ImportError as e:
    print(f"错误：缺少必要的依赖库 - {e}")
    print("请安装依赖：pip install pdfplumber pandas pillow")
    sys.exit(1)


class PDFExamParser:
    """公务员考试PDF解析器"""

    # 常见模块名称（公务员考试标准模块）
    MODULE_KEYWORDS = {
        "常识判断": ["常识判断", "常识", "常识题"],
        "政治理论": ["政治理论", "政治", "马克思主义", "毛泽东思想", "邓小平理论"],
        "数量关系": ["数量关系", "数学", "计算", "算术"],
        "判断推理": ["判断推理", "判断", "推理", "逻辑"],
        "言语理解": ["言语理解", "言语", "语文", "阅读理解"],
        "资料分析": ["资料分析", "资料", "数据分析", "图表分析"]
    }

    # 题目类型关键词
    QUESTION_TYPE_KEYWORDS = {
        "图形推理": ["图形", "图案", "形状", "对称", "旋转"],
        "逻辑判断": ["逻辑", "推理", "判断", "如果那么", "因为所以"],
        "数字推理": ["数字", "数列", "规律", "数学"],
        "类比推理": ["类比", "相似", "对应"],
        "定义判断": ["定义", "概念", "术语"],
        "言语理解": ["阅读", "理解", "主旨", "细节"],
        "常识判断": ["常识", "知识", "文化", "历史", "地理"]
    }

    def __init__(self, pdf_path: str, output_dir: str = "output"):
        """
        初始化PDF解析器

        Args:
            pdf_path: PDF文件路径
            output_dir: 输出目录
        """
        self.pdf_path = Path(pdf_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 创建图片保存目录
        self.images_dir = self.output_dir / "images"
        self.images_dir.mkdir(exist_ok=True)

        # 初始化数据
        self.exam_data = {
            "exam_info": {
                "title": "",
                "source_pdf": str(self.pdf_path.name),
                "process_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_modules": 0,
                "total_questions": 0
            },
            "modules": [],
            "user_progress": {
                "current_mode": "edit",
                "total_answered": 0,
                "total_correct": 0,
                "start_time": None,
                "end_time": None
            }
        }

        # 提取的文本内容
        self.full_text = ""
        self.pages_text = []

    def extract_text_from_pdf(self) -> str:
        """
        从PDF提取文本内容

        Returns:
            提取的文本内容
        """
        print(f"正在解析PDF文件: {self.pdf_path}")

        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                full_text = ""
                for i, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        full_text += f"\n--- 第{i}页 ---\n{text}"
                        self.pages_text.append({
                            "page": i,
                            "text": text,
                            "images": []
                        })
                    print(f"  已处理第 {i}/{len(pdf.pages)} 页")

                self.full_text = full_text
                print(f"PDF解析完成，共提取 {len(full_text)} 个字符")
                return full_text

        except Exception as e:
            print(f"PDF解析失败: {e}")
            raise

    def extract_images_from_pdf(self):
        """从PDF提取图片"""
        print("正在提取PDF中的图片...")

        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                image_count = 0
                for i, page in enumerate(pdf.pages, 1):
                    images = page.images
                    for img_idx, img in enumerate(images):
                        # 这里需要实际实现图片提取逻辑
                        # 由于pdfplumber的图片提取功能有限，这里先记录位置
                        if img:
                            image_count += 1
                            image_info = {
                                "page": i,
                                "index": img_idx,
                                "x0": img.get("x0", 0),
                                "y0": img.get("y0", 0),
                                "x1": img.get("x1", 0),
                                "y1": img.get("y1", 0)
                            }
                            self.pages_text[i-1]["images"].append(image_info)

                print(f"发现 {image_count} 张图片")

        except Exception as e:
            print(f"图片提取失败: {e}")

    def detect_modules(self) -> List[Dict[str, Any]]:
        """
        检测PDF中的模块

        Returns:
            模块列表
        """
        print("正在检测模块...")

        modules = []
        lines = self.full_text.split('\n')

        # 模块标题模式：第一部分 常识判断、第二模块 政治理论 等
        module_patterns = [
            r'第[一二三四五六七八九十]+部分\s+([^\s]+)',  # 第一部分 常识判断
            r'第[一二三四五六七八九十]+模块\s+([^\s]+)',  # 第一模块 政治理论
            r'([^\s]+)\s+模块',  # 常识判断模块
            r'([^\s]+)\s+部分'   # 常识判断部分
        ]

        current_module = None
        module_content = []

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue

            # 检查是否是模块标题
            is_module_title = False
            module_name = None

            for pattern in module_patterns:
                match = re.search(pattern, line)
                if match:
                    module_name = match.group(1)
                    is_module_title = True
                    break

            # 检查是否匹配已知模块关键词
            if not is_module_title:
                for module_key, keywords in self.MODULE_KEYWORDS.items():
                    for keyword in keywords:
                        if keyword in line:
                            module_name = module_key
                            is_module_title = True
                            break
                    if is_module_title:
                        break

            if is_module_title and module_name:
                # 保存上一个模块
                if current_module:
                    modules.append({
                        "name": current_module,
                        "title_line": current_title_line,
                        "content": "\n".join(module_content),
                        "start_line": current_start_line,
                        "end_line": i-1
                    })

                # 开始新模块
                current_module = module_name
                current_title_line = line
                current_start_line = i
                module_content = []
                print(f"  发现模块: {module_name}")

            elif current_module:
                module_content.append(line)

        # 添加最后一个模块
        if current_module:
            modules.append({
                "name": current_module,
                "title_line": current_title_line,
                "content": "\n".join(module_content),
                "start_line": current_start_line,
                "end_line": len(lines)-1
            })

        print(f"共检测到 {len(modules)} 个模块")
        return modules

    def extract_questions_from_module(self, module_content: str, module_name: str) -> List[Dict[str, Any]]:
        """
        从模块内容中提取题目

        Args:
            module_content: 模块文本内容
            module_name: 模块名称

        Returns:
            题目列表
        """
        questions = []
        lines = module_content.split('\n')

        # 中文数字题目编号模式
        chinese_numbers = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十',
                          '十一', '十二', '十三', '十四', '十五', '十六', '十七', '十八', '十九', '二十']

        current_question = None
        question_content = []
        question_number = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 检查是否是题目编号
            is_question_start = False

            # 匹配中文数字编号：一、 二、 三、
            for num in chinese_numbers:
                if line.startswith(f"{num}、"):
                    is_question_start = True
                    question_number = num
                    break

            # 匹配阿拉伯数字编号：1. 2. 3.
            if not is_question_start:
                match = re.match(r'^(\d+)\.\s+(.*)', line)
                if match:
                    is_question_start = True
                    question_number = match.group(1)

            if is_question_start:
                # 保存上一个题目
                if current_question is not None:
                    question_text = "\n".join(question_content)
                    question_data = self.parse_question_text(question_text, question_number, module_name)
                    if question_data:
                        questions.append(question_data)

                # 开始新题目
                current_question = line
                question_content = [line.replace(f"{question_number}、", "").replace(f"{question_number}.", "").strip()]

            elif current_question is not None:
                question_content.append(line)

        # 添加最后一个题目
        if current_question is not None:
            question_text = "\n".join(question_content)
            question_data = self.parse_question_text(question_text, question_number, module_name)
            if question_data:
                questions.append(question_data)

        return questions

    def parse_question_text(self, question_text: str, question_number: str, module_name: str) -> Optional[Dict[str, Any]]:
        """
        解析题目文本，提取题目内容和选项

        Args:
            question_text: 题目文本
            question_number: 题目编号
            module_name: 模块名称

        Returns:
            题目数据字典
        """
        lines = question_text.split('\n')
        if not lines:
            return None

        # 提取选项（A. 选项内容 B. 选项内容 ...）
        options = []
        content_lines = []

        option_pattern = r'^([A-D])\.\s*(.+)$'

        for line in lines:
            line = line.strip()
            match = re.match(option_pattern, line)
            if match:
                option_letter = match.group(1)
                option_text = match.group(2)
                options.append({
                    "option": option_letter,
                    "text": option_text
                })
            else:
                content_lines.append(line)

        # 如果没有找到标准格式的选项，尝试其他格式
        if not options:
            # 尝试匹配：A选项内容 B选项内容
            alt_pattern = r'([A-D])选项\s*(.+)'
            for line in lines:
                match = re.search(alt_pattern, line)
                if match:
                    option_letter = match.group(1)
                    option_text = match.group(2)
                    options.append({
                        "option": option_letter,
                        "text": option_text
                    })

        # 题目内容（去除选项后的部分）
        content = "\n".join(content_lines).strip()

        # 识别题目类型
        question_type = self.detect_question_type(content, module_name)

        # 识别知识点
        knowledge_points = self.detect_knowledge_points(content)

        question_data = {
            "question_id": len(self.exam_data.get("questions", [])) + 1,
            "number": question_number,
            "content": content,
            "content_type": "text",
            "images": [],  # 图片信息将在后续添加
            "options": options,
            "question_type": question_type.get("main_type", "未知类型"),
            "sub_type": question_type.get("sub_type", ""),
            "knowledge_points": knowledge_points,
            "difficulty": "未知",  # 后续可根据答题统计评估
            "user_answer": None,
            "correct_answer": None,
            "ai_suggested_answer": self.suggest_answer(content, options),
            "explanation": None,
            "notes": ""
        }

        return question_data

    def detect_question_type(self, content: str, module_name: str) -> Dict[str, str]:
        """
        检测题目类型

        Args:
            content: 题目内容
            module_name: 模块名称

        Returns:
            题目类型信息
        """
        content_lower = content.lower()

        # 根据模块名称初步判断
        main_type = "单选题"  # 默认

        # 检查题目内容中的关键词
        sub_type = "未知"
        for type_name, keywords in self.QUESTION_TYPE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in content:
                    sub_type = type_name
                    break
            if sub_type != "未知":
                break

        # 如果没有匹配到，使用模块名称作为子类型
        if sub_type == "未知":
            sub_type = module_name

        return {
            "main_type": main_type,
            "sub_type": sub_type
        }

    def detect_knowledge_points(self, content: str) -> List[str]:
        """
        检测知识点

        Args:
            content: 题目内容

        Returns:
            知识点列表
        """
        # 这里实现简单的关键词匹配
        # 实际应用中可以使用更复杂的NLP方法

        knowledge_points = []

        # 常见知识点关键词
        knowledge_keywords = {
            "对称轴": ["对称", "轴对称", "中心对称"],
            "概率计算": ["概率", "可能性", "机会"],
            "几何图形": ["三角形", "圆形", "矩形", "几何"],
            "代数运算": ["代数", "方程", "不等式"],
            "逻辑推理": ["逻辑", "推理", "如果那么"],
            "阅读理解": ["阅读", "理解", "主旨"],
            "宪法知识": ["宪法", "法律", "法规"],
            "历史知识": ["历史", "朝代", "事件"],
            "地理知识": ["地理", "地图", "气候"]
        }

        content_lower = content.lower()
        for point, keywords in knowledge_keywords.items():
            for keyword in keywords:
                if keyword in content_lower:
                    knowledge_points.append(point)
                    break

        return knowledge_points[:3]  # 最多返回3个知识点

    def suggest_answer(self, content: str, options: List[Dict]) -> Optional[str]:
        """
        根据题目内容和选项建议答案

        Args:
            content: 题目内容
            options: 选项列表

        Returns:
            建议的答案（A/B/C/D）或None
        """
        # 这里实现简单的答案建议逻辑
        # 实际应用中可以使用AI模型进行分析

        if not options:
            return None

        # 简单的启发式规则
        # 1. 如果选项中有"全部"、"都"等字眼，可能是多选题的提示
        # 2. 如果题目是问"不正确"的，可能需要反向思考
        # 3. 可以根据选项长度、常见模式等进行简单判断

        # 暂时返回None，由后续的AI分析填充
        return None

    def process_pdf(self) -> Dict[str, Any]:
        """
        处理PDF文件的完整流程

        Returns:
            考试数据字典
        """
        print("开始处理PDF文件...")

        # 1. 提取文本
        self.extract_text_from_pdf()

        # 2. 提取图片（可选）
        try:
            self.extract_images_from_pdf()
        except Exception as e:
            print(f"图片提取跳过: {e}")

        # 3. 检测模块
        modules = self.detect_modules()

        # 4. 提取每个模块的题目
        all_questions = []
        for module in modules:
            print(f"处理模块: {module['name']}")
            questions = self.extract_questions_from_module(module['content'], module['name'])

            module_data = {
                "module_id": len(self.exam_data["modules"]) + 1,
                "name": module['name'],
                "title_pattern": module['title_line'],
                "questions": questions,
                "stats": {
                    "question_count": len(questions),
                    "answered": 0,
                    "correct": 0
                }
            }

            self.exam_data["modules"].append(module_data)
            all_questions.extend(questions)

        # 5. 更新总体信息
        self.exam_data["exam_info"]["total_modules"] = len(modules)
        self.exam_data["exam_info"]["total_questions"] = len(all_questions)

        # 6. 尝试从PDF标题提取考试名称
        if self.pages_text:
            first_page = self.pages_text[0]["text"]
            lines = first_page.split('\n')
            for line in lines[:5]:  # 检查前5行
                if "考试" in line or "真题" in line or "试卷" in line:
                    self.exam_data["exam_info"]["title"] = line.strip()
                    break

        if not self.exam_data["exam_info"]["title"]:
            self.exam_data["exam_info"]["title"] = f"公务员考试真题 - {self.pdf_path.stem}"

        print(f"PDF处理完成，共提取 {len(all_questions)} 道题目")
        return self.exam_data

    def save_to_json(self, filename: str = "exam_data.json"):
        """
        将考试数据保存为JSON文件

        Args:
            filename: 输出文件名
        """
        output_path = self.output_dir / filename

        # 确保输出目录存在
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.exam_data, f, ensure_ascii=False, indent=2)

        print(f"数据已保存到: {output_path}")
        return str(output_path)

    def generate_sample_answer_file(self):
        """生成示例答案文件（供用户编辑）"""
        sample_path = self.output_dir / "sample_answers.json"

        sample_data = {
            "exam_info": self.exam_data["exam_info"],
            "user_answers": []
        }

        for module in self.exam_data["modules"]:
            for question in module["questions"]:
                sample_data["user_answers"].append({
                    "question_id": question["question_id"],
                    "user_answer": None,  # 用户填写
                    "notes": ""  # 用户填写
                })

        with open(sample_path, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, ensure_ascii=False, indent=2)

        print(f"示例答案文件已生成: {sample_path}")
        return str(sample_path)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='公务员考试PDF真题解析工具')
    parser.add_argument('--input', '-i', required=True, help='输入PDF文件路径')
    parser.add_argument('--output', '-o', default='output', help='输出目录')
    parser.add_argument('--json', '-j', default='exam_data.json', help='输出JSON文件名')

    args = parser.parse_args()

    # 检查输入文件
    if not os.path.exists(args.input):
        print(f"错误：输入文件不存在 - {args.input}")
        sys.exit(1)

    try:
        # 创建解析器并处理PDF
        parser = PDFExamParser(args.input, args.output)
        exam_data = parser.process_pdf()

        # 保存数据
        json_path = parser.save_to_json(args.json)

        # 生成示例答案文件
        sample_path = parser.generate_sample_answer_file()

        print("\n" + "="*50)
        print("处理完成！")
        print(f"1. 完整数据: {json_path}")
        print(f"2. 答案模板: {sample_path}")
        print(f"3. 图片目录: {parser.images_dir}")
        print("\n下一步：")
        print("1. 编辑 sample_answers.json 文件填写答案")
        print("2. 运行 answer_checker.py 进行批改")
        print("3. 运行 report_generator.py 生成分析报告")
        print("="*50)

    except Exception as e:
        print(f"处理失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()