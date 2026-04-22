#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数 - 公务员考试PDF处理工具通用函数
"""

import os
import sys
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime


def ensure_directory(path: str) -> Path:
    """确保目录存在"""
    path_obj = Path(path)
    path_obj.mkdir(parents=True, exist_ok=True)
    return path_obj


def save_json(data: Dict[str, Any], filepath: str, indent: int = 2) -> str:
    """保存数据为JSON文件"""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)

    return str(path)


def load_json(filepath: str) -> Dict[str, Any]:
    """加载JSON文件"""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在: {filepath}")

    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def format_timestamp(timestamp: Optional[str] = None) -> str:
    """格式化时间戳"""
    if timestamp:
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            return dt.strftime("%Y年%m月%d日 %H:%M:%S")
        except:
            return timestamp
    return datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")


def format_duration(seconds: int) -> str:
    """格式化持续时间"""
    if seconds < 60:
        return f"{seconds}秒"
    elif seconds < 3600:
        minutes = seconds // 60
        remaining_seconds = seconds % 60
        return f"{minutes}分{remaining_seconds}秒"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}小时{minutes}分"


def extract_chinese_number(text: str) -> Optional[str]:
    """提取中文数字"""
    chinese_numbers = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
        '十一': 11, '十二': 12, '十三': 13, '十四': 14, '十五': 15,
        '十六': 16, '十七': 17, '十八': 18, '十九': 19, '二十': 20
    }

    # 匹配中文数字模式
    patterns = [
        r'([一二三四五六七八九十]+)[、.]',
        r'第([一二三四五六七八九十]+)部分',
        r'第([一二三四五六七八九十]+)模块',
        r'([一二三四五六七八九十]+)\s*题'
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            num_text = match.group(1)
            return num_text

    return None


def convert_chinese_to_arabic(chinese_num: str) -> Optional[int]:
    """将中文数字转换为阿拉伯数字"""
    chinese_numbers = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
        '十一': 11, '十二': 12, '十三': 13, '十四': 14, '十五': 15,
        '十六': 16, '十七': 17, '十八': 18, '十九': 19, '二十': 20
    }

    return chinese_numbers.get(chinese_num)


def clean_text(text: str) -> str:
    """清理文本"""
    if not text:
        return ""

    # 移除多余的空格和换行
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\n+', '\n', text)

    # 移除特殊字符（保留中文、英文、数字和常用标点）
    text = re.sub(r'[^一-龥a-zA-Z0-9\s.,，。!?！？:：;；()（）【】《》"\'\-]', '', text)

    return text.strip()


def split_options(text: str) -> List[Dict[str, str]]:
    """分割选项文本"""
    options = []

    # 匹配 A. 选项内容 B. 选项内容 格式
    pattern = r'([A-D])\.\s*([^A-D\.]+)(?=[A-D]\.|$)'
    matches = re.findall(pattern, text)

    for option_letter, option_text in matches:
        options.append({
            "option": option_letter.strip(),
            "text": option_text.strip()
        })

    # 如果没有匹配到标准格式，尝试其他格式
    if not options:
        # 尝试匹配 A选项内容 B选项内容 格式
        alt_pattern = r'([A-D])选项\s*([^A-D选项]+)(?=[A-D]选项|$)'
        alt_matches = re.findall(alt_pattern, text)

        for option_letter, option_text in alt_matches:
            options.append({
                "option": option_letter.strip(),
                "text": option_text.strip()
            })

    return options


def calculate_accuracy(correct: int, total: int) -> float:
    """计算正确率"""
    if total == 0:
        return 0.0
    return round(correct / total * 100, 2)


def get_performance_rating(accuracy: float) -> Dict[str, str]:
    """获取表现评级"""
    if accuracy >= 90:
        return {"rating": "优秀", "emoji": "⭐⭐⭐⭐⭐", "color": "green"}
    elif accuracy >= 80:
        return {"rating": "良好", "emoji": "⭐⭐⭐⭐", "color": "blue"}
    elif accuracy >= 60:
        return {"rating": "及格", "emoji": "⭐⭐⭐", "color": "orange"}
    else:
        return {"rating": "需加强", "emoji": "⭐⭐", "color": "red"}


def generate_progress_bar(percentage: float, length: int = 20) -> str:
    """生成进度条"""
    filled = int(percentage / 100 * length)
    return "█" * filled + "░" * (length - filled)


def validate_answer(answer: str) -> bool:
    """验证答案格式"""
    if answer is None:
        return True  # 允许空答案

    answer_str = str(answer).strip().upper()
    return answer_str in ['A', 'B', 'C', 'D', '']


def compare_answers(user_answer: str, correct_answer: str) -> bool:
    """比较答案"""
    if user_answer is None or correct_answer is None:
        return False

    user_str = str(user_answer).strip().upper()
    correct_str = str(correct_answer).strip().upper()

    return user_str == correct_str


def get_module_color(module_name: str) -> str:
    """获取模块颜色"""
    color_map = {
        "常识判断": "#FF6B6B",
        "政治理论": "#4ECDC4",
        "数量关系": "#45B7D1",
        "判断推理": "#96CEB4",
        "言语理解": "#FFEAA7",
        "资料分析": "#DDA0DD"
    }

    return color_map.get(module_name, "#CCCCCC")


def create_example_data() -> Dict[str, Any]:
    """创建示例数据"""
    return {
        "exam_info": {
            "title": "公务员考试真题示例",
            "source_pdf": "example.pdf",
            "process_date": format_timestamp(),
            "total_modules": 3,
            "total_questions": 15
        },
        "modules": [
            {
                "module_id": 1,
                "name": "常识判断",
                "questions": [
                    {
                        "question_id": 1,
                        "number": "一",
                        "content": "我国宪法规定，中华人民共和国的一切权力属于（）。",
                        "options": [
                            {"option": "A", "text": "全国人民代表大会"},
                            {"option": "B", "text": "国务院"},
                            {"option": "C", "text": "人民"},
                            {"option": "D", "text": "中国共产党"}
                        ],
                        "question_type": "单选题",
                        "knowledge_points": ["宪法", "政治理论"],
                        "user_answer": "C",
                        "correct_answer": "C",
                        "explanation": "根据《中华人民共和国宪法》第二条规定，中华人民共和国的一切权力属于人民。"
                    }
                ]
            }
        ]
    }


if __name__ == "__main__":
    # 测试工具函数
    print("工具函数测试:")
    print(f"格式化时间: {format_timestamp()}")
    print(f"格式化持续时间: {format_duration(3665)}")

    text = "一、我国宪法规定... A. 选项A B. 选项B C. 选项C D. 选项D"
    print(f"提取中文数字: {extract_chinese_number(text)}")
    print(f"分割选项: {split_options(text)}")

    print(f"计算正确率: {calculate_accuracy(8, 10)}%")
    print(f"表现评级: {get_performance_rating(85)}")

    print(f"生成进度条: {generate_progress_bar(75)}")
    print(f"验证答案: {validate_answer('A')}")
    print(f"比较答案: {compare_answers('A', 'A')}")