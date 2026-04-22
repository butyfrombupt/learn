#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
答案批改脚本 - 公务员考试真题答案批改工具
主要功能：批改用户答案，计算成绩，生成统计数据
"""

import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any


class AnswerChecker:
    """答案批改器"""

    def __init__(self, exam_data_file: str, user_answers_file: Optional[str] = None):
        """
        初始化答案批改器

        Args:
            exam_data_file: 考试数据JSON文件
            user_answers_file: 用户答案文件（可选，如果与exam_data_file相同则从中读取）
        """
        self.exam_data_file = Path(exam_data_file)
        self.user_answers_file = Path(user_answers_file) if user_answers_file else self.exam_data_file

        # 加载数据
        self.exam_data = self.load_json_file(self.exam_data_file)
        self.user_answers = self.load_json_file(self.user_answers_file)

        # 批改结果
        self.checking_results = {
            "checking_info": {
                "check_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "exam_file": str(self.exam_data_file),
                "answers_file": str(self.user_answers_file)
            },
            "overall_stats": {
                "total_questions": 0,
                "answered_questions": 0,
                "correct_questions": 0,
                "accuracy": 0.0,
                "total_score": 0,
                "max_score": 0,
                "time_spent_seconds": 0
            },
            "module_stats": [],
            "knowledge_point_stats": [],
            "question_type_stats": [],
            "wrong_questions": [],
            "improvement_suggestions": []
        }

    def load_json_file(self, filepath: Path) -> Dict[str, Any]:
        """加载JSON文件"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载JSON文件失败 {filepath}: {e}")
            raise

    def check_answers(self) -> Dict[str, Any]:
        """批改答案主函数"""
        print("开始批改答案...")

        # 初始化统计数据
        total_questions = 0
        answered_questions = 0
        correct_questions = 0
        total_score = 0
        max_score = 0

        # 处理每个模块
        for module in self.exam_data.get("modules", []):
            module_name = module.get("name", "未知模块")
            module_questions = module.get("questions", [])
            module_stats = self.check_module_answers(module, module_name)

            # 更新总体统计
            total_questions += module_stats["total_questions"]
            answered_questions += module_stats["answered_questions"]
            correct_questions += module_stats["correct_questions"]
            total_score += module_stats["score"]
            max_score += module_stats["max_score"]

            self.checking_results["module_stats"].append(module_stats)

        # 计算总体统计
        accuracy = (correct_questions / answered_questions * 100) if answered_questions > 0 else 0

        self.checking_results["overall_stats"].update({
            "total_questions": total_questions,
            "answered_questions": answered_questions,
            "correct_questions": correct_questions,
            "accuracy": round(accuracy, 2),
            "total_score": total_score,
            "max_score": max_score
        })

        # 分析知识点掌握情况
        self.analyze_knowledge_points()

        # 分析题目类型表现
        self.analyze_question_types()

        # 生成改进建议
        self.generate_improvement_suggestions()

        print(f"批改完成！正确率: {accuracy:.2f}%")
        return self.checking_results

    def check_module_answers(self, module: Dict[str, Any], module_name: str) -> Dict[str, Any]:
        """批改单个模块的答案"""
        questions = module.get("questions", [])
        module_stats = {
            "module_name": module_name,
            "module_id": module.get("module_id", 0),
            "total_questions": len(questions),
            "answered_questions": 0,
            "correct_questions": 0,
            "accuracy": 0.0,
            "score": 0,
            "max_score": 0,
            "question_details": []
        }

        for question in questions:
            question_id = question.get("question_id", 0)
            question_result = self.check_single_question(question)

            module_stats["question_details"].append(question_result)

            if question_result["answered"]:
                module_stats["answered_questions"] += 1
                if question_result["correct"]:
                    module_stats["correct_questions"] += 1
                    module_stats["score"] += question.get("score", 1)

            module_stats["max_score"] += question.get("score", 1)

        # 计算模块正确率
        if module_stats["answered_questions"] > 0:
            module_stats["accuracy"] = round(
                module_stats["correct_questions"] / module_stats["answered_questions"] * 100, 2
            )

        return module_stats

    def check_single_question(self, question: Dict[str, Any]) -> Dict[str, Any]:
        """批改单个题目"""
        question_id = question.get("question_id", 0)
        user_answer = question.get("user_answer")
        correct_answer = question.get("correct_answer")
        ai_suggested_answer = question.get("ai_suggested_answer")

        # 确定参考答案（优先使用correct_answer，其次使用ai_suggested_answer）
        reference_answer = correct_answer if correct_answer is not None else ai_suggested_answer

        result = {
            "question_id": question_id,
            "question_number": question.get("number", ""),
            "module": question.get("sub_type", "未知"),
            "answered": user_answer is not None,
            "user_answer": user_answer,
            "reference_answer": reference_answer,
            "correct": False,
            "score": 0,
            "knowledge_points": question.get("knowledge_points", []),
            "question_type": question.get("question_type", "未知"),
            "sub_type": question.get("sub_type", ""),
            "difficulty": question.get("difficulty", "未知")
        }

        if user_answer is not None and reference_answer is not None:
            # 比较答案（不区分大小写）
            result["correct"] = str(user_answer).strip().upper() == str(reference_answer).strip().upper()
            if result["correct"]:
                result["score"] = question.get("score", 1)

            # 记录错题
            if not result["correct"]:
                wrong_question = {
                    "question_id": question_id,
                    "module": result["module"],
                    "question_content": question.get("content", "")[:100] + "...",
                    "user_answer": user_answer,
                    "correct_answer": reference_answer,
                    "explanation": question.get("explanation", ""),
                    "knowledge_points": result["knowledge_points"],
                    "question_type": result["question_type"]
                }
                self.checking_results["wrong_questions"].append(wrong_question)

        return result

    def analyze_knowledge_points(self):
        """分析知识点掌握情况"""
        knowledge_stats = {}

        # 收集所有题目的知识点信息
        for module in self.exam_data.get("modules", []):
            for question in module.get("questions", []):
                knowledge_points = question.get("knowledge_points", [])
                question_id = question.get("question_id", 0)
                user_answer = question.get("user_answer")
                correct_answer = question.get("correct_answer") or question.get("ai_suggested_answer")

                for point in knowledge_points:
                    if point not in knowledge_stats:
                        knowledge_stats[point] = {
                            "total_questions": 0,
                            "answered_questions": 0,
                            "correct_questions": 0,
                            "question_ids": []
                        }

                    knowledge_stats[point]["total_questions"] += 1
                    knowledge_stats[point]["question_ids"].append(question_id)

                    if user_answer is not None:
                        knowledge_stats[point]["answered_questions"] += 1
                        if correct_answer is not None and str(user_answer).upper() == str(correct_answer).upper():
                            knowledge_stats[point]["correct_questions"] += 1

        # 计算每个知识点的正确率
        for point, stats in knowledge_stats.items():
            accuracy = 0
            if stats["answered_questions"] > 0:
                accuracy = round(stats["correct_questions"] / stats["answered_questions"] * 100, 2)

            self.checking_results["knowledge_point_stats"].append({
                "knowledge_point": point,
                "total_questions": stats["total_questions"],
                "answered_questions": stats["answered_questions"],
                "correct_questions": stats["correct_questions"],
                "accuracy": accuracy,
                "question_ids": stats["question_ids"][:10]  # 只显示前10个题目ID
            })

        # 按正确率排序
        self.checking_results["knowledge_point_stats"].sort(key=lambda x: x["accuracy"])

    def analyze_question_types(self):
        """分析题目类型表现"""
        type_stats = {}

        # 收集所有题目的类型信息
        for module in self.exam_data.get("modules", []):
            for question in module.get("questions", []):
                question_type = question.get("question_type", "未知")
                sub_type = question.get("sub_type", "")
                type_key = f"{question_type} - {sub_type}" if sub_type else question_type

                question_id = question.get("question_id", 0)
                user_answer = question.get("user_answer")
                correct_answer = question.get("correct_answer") or question.get("ai_suggested_answer")

                if type_key not in type_stats:
                    type_stats[type_key] = {
                        "total_questions": 0,
                        "answered_questions": 0,
                        "correct_questions": 0,
                        "question_ids": []
                    }

                type_stats[type_key]["total_questions"] += 1
                type_stats[type_key]["question_ids"].append(question_id)

                if user_answer is not None:
                    type_stats[type_key]["answered_questions"] += 1
                    if correct_answer is not None and str(user_answer).upper() == str(correct_answer).upper():
                        type_stats[type_key]["correct_questions"] += 1

        # 计算每种类型的正确率
        for type_key, stats in type_stats.items():
            accuracy = 0
            if stats["answered_questions"] > 0:
                accuracy = round(stats["correct_questions"] / stats["answered_questions"] * 100, 2)

            self.checking_results["question_type_stats"].append({
                "question_type": type_key,
                "total_questions": stats["total_questions"],
                "answered_questions": stats["answered_questions"],
                "correct_questions": stats["correct_questions"],
                "accuracy": accuracy,
                "question_ids": stats["question_ids"][:10]
            })

        # 按正确率排序
        self.checking_results["question_type_stats"].sort(key=lambda x: x["accuracy"])

    def generate_improvement_suggestions(self):
        """生成改进建议"""
        suggestions = []

        # 总体表现建议
        overall_accuracy = self.checking_results["overall_stats"]["accuracy"]
        if overall_accuracy < 60:
            suggestions.append("总体正确率较低，建议系统复习所有模块的基础知识")
        elif overall_accuracy < 80:
            suggestions.append("总体表现良好，但仍有提升空间，建议重点突破薄弱环节")
        else:
            suggestions.append("总体表现优秀，继续保持，可以挑战更高难度的题目")

        # 模块表现建议
        for module_stat in self.checking_results["module_stats"]:
            if module_stat["accuracy"] < 60:
                suggestions.append(
                    f"模块'{module_stat['module_name']}'正确率较低({module_stat['accuracy']}%)，需要重点复习"
                )

        # 知识点建议
        weak_points = [
            point for point in self.checking_results["knowledge_point_stats"]
            if point["answered_questions"] > 0 and point["accuracy"] < 60
        ]
        if weak_points:
            weak_point_names = [point["knowledge_point"] for point in weak_points[:3]]
            suggestions.append(
                f"知识点薄弱环节：{', '.join(weak_point_names)}，建议针对性练习"
            )

        # 题目类型建议
        weak_types = [
            qtype for qtype in self.checking_results["question_type_stats"]
            if qtype["answered_questions"] > 0 and qtype["accuracy"] < 60
        ]
        if weak_types:
            weak_type_names = [qtype["question_type"] for qtype in weak_types[:2]]
            suggestions.append(
                f"题目类型薄弱环节：{', '.join(weak_type_names)}，需要加强练习"
            )

        self.checking_results["improvement_suggestions"] = suggestions

    def save_results(self, output_file: str = "checking_results.json"):
        """保存批改结果"""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.checking_results, f, ensure_ascii=False, indent=2)

        print(f"批改结果已保存到: {output_path}")
        return str(output_path)

    def generate_summary(self) -> str:
        """生成文本摘要"""
        stats = self.checking_results["overall_stats"]

        summary = f"""
答案批改摘要
============

考试文件: {self.checking_results['checking_info']['exam_file']}
批改时间: {self.checking_results['checking_info']['check_date']}

总体统计:
--------
总题数: {stats['total_questions']}
已答题数: {stats['answered_questions']}
正确题数: {stats['correct_questions']}
正确率: {stats['accuracy']}%
总得分: {stats['total_score']} / {stats['max_score']}

模块表现:
--------
"""
        for module_stat in self.checking_results["module_stats"]:
            summary += f"{module_stat['module_name']}: {module_stat['accuracy']}% ({module_stat['correct_questions']}/{module_stat['answered_questions']})\n"

        summary += f"""
薄弱知识点 (正确率 < 60%):
------------------------
"""
        weak_points = [
            point for point in self.checking_results["knowledge_point_stats"]
            if point["answered_questions"] > 0 and point["accuracy"] < 60
        ]
        for point in weak_points[:5]:  # 只显示前5个
            summary += f"{point['knowledge_point']}: {point['accuracy']}% ({point['correct_questions']}/{point['answered_questions']})\n"

        summary += f"""
改进建议:
--------
"""
        for i, suggestion in enumerate(self.checking_results["improvement_suggestions"][:5], 1):
            summary += f"{i}. {suggestion}\n"

        return summary


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='公务员考试真题答案批改工具')
    parser.add_argument('--exam', '-e', required=True, help='考试数据JSON文件')
    parser.add_argument('--answers', '-a', help='用户答案JSON文件（如与考试数据文件相同可不指定）')
    parser.add_argument('--output', '-o', default='checking_results.json', help='输出结果文件')
    parser.add_argument('--summary', '-s', action='store_true', help='生成文本摘要')

    args = parser.parse_args()

    # 检查输入文件
    if not os.path.exists(args.exam):
        print(f"错误：考试数据文件不存在 - {args.exam}")
        sys.exit(1)

    if args.answers and not os.path.exists(args.answers):
        print(f"错误：答案文件不存在 - {args.answers}")
        sys.exit(1)

    try:
        # 创建批改器并批改答案
        checker = AnswerChecker(args.exam, args.answers)
        results = checker.check_answers()

        # 保存结果
        output_path = checker.save_results(args.output)

        # 生成摘要
        if args.summary:
            summary = checker.generate_summary()
            print(summary)

            # 保存摘要到文件
            summary_file = Path(args.output).with_suffix('.txt')
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(summary)
            print(f"摘要已保存到: {summary_file}")

        print("\n" + "="*50)
        print("批改完成！")
        print(f"结果文件: {output_path}")
        print(f"总体正确率: {results['overall_stats']['accuracy']}%")
        print(f"错题数量: {len(results['wrong_questions'])}")
        print("="*50)

        # 显示前5个错题
        if results['wrong_questions']:
            print("\n前5个错题:")
            for i, question in enumerate(results['wrong_questions'][:5], 1):
                print(f"{i}. 第{question['question_id']}题 ({question['module']})")
                print(f"   你的答案: {question['user_answer']} | 正确答案: {question['correct_answer']}")

    except Exception as e:
        print(f"批改失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()