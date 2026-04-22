#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报告生成脚本 - 公务员考试真题分析报告生成工具
主要功能：根据批改结果生成详细的分析报告
"""

import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import jinja2


class ReportGenerator:
    """报告生成器"""

    def __init__(self, checking_results_file: str, template_file: Optional[str] = None):
        """
        初始化报告生成器

        Args:
            checking_results_file: 批改结果JSON文件
            template_file: 报告模板文件（可选）
        """
        self.checking_results_file = Path(checking_results_file)
        self.template_file = Path(template_file) if template_file else None

        # 加载数据
        self.checking_results = self.load_json_file(self.checking_results_file)

        # 报告数据
        self.report_data = {}

    def load_json_file(self, filepath: Path) -> Dict[str, Any]:
        """加载JSON文件"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载JSON文件失败 {filepath}: {e}")
            raise

    def prepare_report_data(self, student_name: str = "考生") -> Dict[str, Any]:
        """准备报告数据"""
        print("准备报告数据...")

        stats = self.checking_results["overall_stats"]
        module_stats = self.checking_results["module_stats"]
        knowledge_stats = self.checking_results["knowledge_point_stats"]
        type_stats = self.checking_results["question_type_stats"]
        wrong_questions = self.checking_results["wrong_questions"]

        # 总体统计
        self.report_data = {
            "report_date": datetime.now().strftime("%Y年%m月%d日 %H:%M"),
            "exam_title": "公务员考试真题",
            "student_name": student_name,
            "skill_version": "1.0.0",
            "total_questions": stats["total_questions"],
            "answered_questions": stats["answered_questions"],
            "correct_questions": stats["correct_questions"],
            "accuracy": f"{stats['accuracy']:.2f}",
            "total_score": stats["total_score"],
            "max_score": stats["max_score"],
            "score_percentage": f"{stats['total_score'] / stats['max_score'] * 100:.1f}" if stats["max_score"] > 0 else "0.0",
            "answered_percentage": f"{stats['answered_questions'] / stats['total_questions'] * 100:.1f}" if stats["total_questions"] > 0 else "0.0",
            "time_spent": "待记录",
            "avg_time_per_question": "待记录"
        }

        # 总体评价
        accuracy = stats["accuracy"]
        if accuracy >= 90:
            self.report_data["overall_rating"] = "优秀"
        elif accuracy >= 80:
            self.report_data["overall_rating"] = "良好"
        elif accuracy >= 60:
            self.report_data["overall_rating"] = "及格"
        else:
            self.report_data["overall_rating"] = "需要努力"

        # 模块表现
        self.report_data["modules"] = []
        for module in module_stats:
            accuracy = module["accuracy"]
            if accuracy >= 90:
                rating = "优秀"
                rating_emoji = "⭐⭐⭐⭐⭐"
            elif accuracy >= 80:
                rating = "良好"
                rating_emoji = "⭐⭐⭐⭐"
            elif accuracy >= 60:
                rating = "及格"
                rating_emoji = "⭐⭐⭐"
            else:
                rating = "需加强"
                rating_emoji = "⭐⭐"

            # 生成进度条
            bar_length = 20
            filled = int(accuracy / 100 * bar_length)
            accuracy_bar = "█" * filled + "░" * (bar_length - filled)

            self.report_data["modules"].append({
                "name": module["module_name"],
                "question_count": module["total_questions"],
                "correct_count": module["correct_questions"],
                "accuracy": f"{accuracy:.2f}",
                "score": module["score"],
                "max_score": module["max_score"],
                "rating": rating,
                "rating_emoji": rating_emoji,
                "accuracy_bar": accuracy_bar
            })

        # 知识点分析
        strong_points = []
        weak_points = []
        for point in knowledge_stats:
            if point["answered_questions"] > 0:
                accuracy = point["accuracy"]
                point_data = {
                    "name": point["knowledge_point"],
                    "accuracy": f"{accuracy:.2f}",
                    "question_count": point["answered_questions"],
                    "related_questions": ", ".join(map(str, point["question_ids"][:5]))
                }

                if accuracy >= 80:
                    strong_points.append(point_data)
                elif accuracy <= 60:
                    weak_points.append(point_data)

        self.report_data["strong_knowledge_points"] = strong_points[:10]  # 最多显示10个
        self.report_data["weak_knowledge_points"] = weak_points[:10]  # 最多显示10个

        # 题目类型分析
        self.report_data["question_types"] = []
        for type_stat in type_stats:
            if type_stat["answered_questions"] > 0:
                accuracy = type_stat["accuracy"]
                if accuracy >= 80:
                    suggestion = "掌握良好，继续保持"
                elif accuracy >= 60:
                    suggestion = "基本掌握，可适当练习"
                else:
                    suggestion = "需要重点练习"

                self.report_data["question_types"].append({
                    "name": type_stat["question_type"],
                    "question_count": type_stat["answered_questions"],
                    "correct_count": type_stat["correct_questions"],
                    "accuracy": f"{accuracy:.2f}",
                    "suggestion": suggestion
                })

        # 错题分析
        self.report_data["wrong_questions"] = []
        for question in wrong_questions[:20]:  # 最多显示20个错题
            self.report_data["wrong_questions"].append({
                "question_id": question["question_id"],
                "module": question["module"],
                "content": question["question_content"],
                "user_answer": question["user_answer"],
                "correct_answer": question["correct_answer"],
                "explanation": question["explanation"],
                "knowledge_points": ", ".join(question["knowledge_points"]),
                "suggestion": "建议复习相关知识点并多做类似题目"
            })

        # 改进建议
        self.report_data["improvement_suggestions"] = self.checking_results["improvement_suggestions"]

        # 时间管理建议
        self.report_data["time_management_tips"] = [
            "每个模块预留足够时间，避免在某一题上花费过多时间",
            "先做熟悉的题目，难题留到最后",
            "留出10-15分钟检查时间"
        ]

        # 答题策略
        self.report_data["answering_strategy"] = [
            "仔细阅读题目，理解题意后再作答",
            "排除明显错误的选项",
            "对于不确定的题目，先标记，最后再回来思考"
        ]

        # 检查方法
        self.report_data["review_method"] = [
            "检查答题卡填涂是否正确",
            "复查标记的不确定题目",
            "检查计算题的计算过程"
        ]

        print("报告数据准备完成")
        return self.report_data

    def generate_report_from_template(self, template_content: str) -> str:
        """使用模板生成报告"""
        try:
            # 创建Jinja2环境
            env = jinja2.Environment(
                loader=jinja2.DictLoader({'template': template_content}),
                trim_blocks=True,
                lstrip_blocks=True
            )

            # 添加自定义过滤器
            env.filters['truncate'] = lambda s, length: s[:length] + '...' if len(s) > length else s

            # 渲染模板
            template = env.get_template('template')
            report = template.render(**self.report_data)

            return report

        except Exception as e:
            print(f"模板渲染失败: {e}")
            # 如果模板渲染失败，生成简单报告
            return self.generate_simple_report()

    def generate_simple_report(self) -> str:
        """生成简单文本报告"""
        report = f"""公务员考试真题分析报告
{'='*50}

报告时间：{self.report_data['report_date']}
考生：{self.report_data['student_name']}
考试：{self.report_data['exam_title']}

总体统计
{'='*50}
总题数：{self.report_data['total_questions']}
已答题数：{self.report_data['answered_questions']}
正确题数：{self.report_data['correct_questions']}
正确率：{self.report_data['accuracy']}%
总得分：{self.report_data['total_score']}/{self.report_data['max_score']}
总体评价：{self.report_data['overall_rating']}

模块表现
{'='*50}
"""
        for module in self.report_data["modules"]:
            report += f"{module['name']}: {module['accuracy']}% ({module['correct_count']}/{module['question_count']}) {module['rating_emoji']}\n"

        report += f"""
知识点掌握情况
{'='*50}
掌握较好的知识点：
"""
        for point in self.report_data["strong_knowledge_points"][:5]:
            report += f"- {point['name']} ({point['accuracy']}%)\n"

        report += "\n需要加强的知识点：\n"
        for point in self.report_data["weak_knowledge_points"][:5]:
            report += f"- {point['name']} ({point['accuracy']}%)\n"

        report += f"""
错题分析（前10题）
{'='*50}
"""
        for i, question in enumerate(self.report_data["wrong_questions"][:10], 1):
            report += f"{i}. 第{question['question_id']}题 ({question['module']})\n"
            report += f"   你的答案：{question['user_answer']} | 正确答案：{question['correct_answer']}\n"
            report += f"   知识点：{question['knowledge_points']}\n\n"

        report += f"""
改进建议
{'='*50}
"""
        for i, suggestion in enumerate(self.report_data["improvement_suggestions"][:5], 1):
            report += f"{i}. {suggestion}\n"

        report += f"""
{'='*50}
报告生成工具：exam-pdf-processor v{self.report_data['skill_version']}
"""

        return report

    def generate_report(self, output_file: str = "analysis_report.md", student_name: str = "考生") -> str:
        """生成报告"""
        print("生成分析报告...")

        # 准备数据
        self.prepare_report_data(student_name)

        # 读取模板或使用默认模板
        if self.template_file and self.template_file.exists():
            with open(self.template_file, 'r', encoding='utf-8') as f:
                template_content = f.read()
            report_content = self.generate_report_from_template(template_content)
        else:
            # 使用内置的简单模板
            template_content = self.get_default_template()
            report_content = self.generate_report_from_template(template_content)

        # 保存报告
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)

        print(f"分析报告已保存到: {output_path}")
        return str(output_path)

    def get_default_template(self) -> str:
        """获取默认模板"""
        return """# 公务员考试真题分析报告

**报告生成时间：** {{ report_date }}
**考试名称：** {{ exam_title }}
**考生：** {{ student_name }}

---

## 📊 总体统计

| 项目 | 数值 | 百分比 |
|------|------|--------|
| 总题数 | {{ total_questions }} | 100% |
| 已答题数 | {{ answered_questions }} | {{ answered_percentage }}% |
| 正确题数 | {{ correct_questions }} | {{ accuracy }}% |
| 总得分 | {{ total_score }} / {{ max_score }} | {{ score_percentage }}% |

**总体评价：** {{ overall_rating }}

---

## 📈 模块表现分析

| 模块 | 题数 | 正确数 | 正确率 | 得分 | 表现评级 |
|------|------|--------|--------|------|----------|
{% for module in modules %}| {{ module.name }} | {{ module.question_count }} | {{ module.correct_count }} | {{ module.accuracy }}% | {{ module.score }}/{{ module.max_score }} | {{ module.rating_emoji }} |
{% endfor %}

---

## 🎯 知识点掌握情况

### 掌握较好的知识点（正确率 ≥ 80%）
{% for point in strong_knowledge_points %}
- **{{ point.name }}** ({{ point.accuracy }}%) - {{ point.question_count }}题
{% else %}
- 暂无掌握特别好的知识点
{% endfor %}

### 需要加强的知识点（正确率 ≤ 60%）
{% for point in weak_knowledge_points %}
- **{{ point.name }}** ({{ point.accuracy }}%) - {{ point.question_count }}题
{% else %}
- 暂无特别薄弱的知识点
{% endfor %}

---

## 📝 题目类型分析

| 题目类型 | 题数 | 正确数 | 正确率 | 建议 |
|----------|------|--------|--------|------|
{% for type in question_types %}| {{ type.name }} | {{ type.question_count }} | {{ type.correct_count }} | {{ type.accuracy }}% | {{ type.suggestion }} |
{% endfor %}

---

## ❌ 错题分析（前10题）

{% for question in wrong_questions[:10] %}
### {{ loop.index }}. 第{{ question.question_id }}题（{{ question.module }}）
**题目：** {{ question.content|truncate(100) }}

**你的答案：** {{ question.user_answer }} ❌
**正确答案：** {{ question.correct_answer }}

**知识点：** {{ question.knowledge_points }}

**建议：** {{ question.suggestion }}

---
{% endfor %}

---

## 💡 学习建议

{% for suggestion in improvement_suggestions[:5] %}
{{ loop.index }}. {{ suggestion }}
{% endfor %}

### 考试技巧
- **时间管理：** {{ time_management_tips|join('；') }}
- **答题策略：** {{ answering_strategy|join('；') }}
- **检查方法：** {{ review_method|join('；') }}

---

**祝你学习进步，考试顺利！** 🎓

*报告生成工具：exam-pdf-processor v{{ skill_version }}*"""


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='公务员考试真题分析报告生成工具')
    parser.add_argument('--results', '-r', required=True, help='批改结果JSON文件')
    parser.add_argument('--template', '-t', help='报告模板文件（可选）')
    parser.add_argument('--output', '-o', default='analysis_report.md', help='输出报告文件')
    parser.add_argument('--name', '-n', default='考生', help='考生姓名')

    args = parser.parse_args()

    # 检查输入文件
    if not os.path.exists(args.results):
        print(f"错误：批改结果文件不存在 - {args.results}")
        sys.exit(1)

    if args.template and not os.path.exists(args.template):
        print(f"错误：模板文件不存在 - {args.template}")
        sys.exit(1)

    try:
        # 创建报告生成器并生成报告
        generator = ReportGenerator(args.results, args.template)
        report_path = generator.generate_report(args.output, args.name)

        print("\n" + "="*50)
        print("报告生成完成！")
        print(f"报告文件: {report_path}")
        print("="*50)

        # 显示报告摘要
        print("\n报告摘要:")
        print("-" * 30)
        print(f"考生: {args.name}")
        print(f"总体正确率: {generator.report_data['accuracy']}%")
        print(f"总体评价: {generator.report_data['overall_rating']}")

        if generator.report_data['modules']:
            print("\n模块表现:")
            for module in generator.report_data['modules'][:3]:  # 显示前3个模块
                print(f"  {module['name']}: {module['accuracy']}%")

        if generator.report_data['wrong_questions']:
            print(f"\n错题数量: {len(generator.report_data['wrong_questions'])}")

    except Exception as e:
        print(f"报告生成失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()