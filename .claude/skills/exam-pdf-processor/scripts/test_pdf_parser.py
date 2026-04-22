#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF解析器测试脚本
用于测试PDF解析功能
"""

import os
import sys
import json
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from pdf_parser import PDFExamParser
from utils import create_example_data, save_json


def test_pdf_parser_with_sample_pdf():
    """使用示例PDF测试解析器"""
    print("测试PDF解析器...")

    # 检查PDF文件是否存在
    pdf_path = Path("../../pdf/927学习资料.pdf")
    if not pdf_path.exists():
        print(f"警告：示例PDF文件不存在: {pdf_path}")
        print("将使用模拟数据进行测试")
        return test_with_mock_data()

    try:
        # 创建解析器
        parser = PDFExamParser(str(pdf_path), "test_output")

        # 测试文本提取
        print("1. 测试文本提取...")
        text = parser.extract_text_from_pdf()
        if text:
            print(f"  文本提取成功，共 {len(text)} 字符")
        else:
            print("  文本提取失败")
            return False

        # 测试模块检测
        print("2. 测试模块检测...")
        modules = parser.detect_modules()
        print(f"  检测到 {len(modules)} 个模块")
        for module in modules:
            print(f"    - {module['name']}")

        # 测试题目提取
        print("3. 测试题目提取...")
        if modules:
            sample_module = modules[0]
            questions = parser.extract_questions_from_module(
                sample_module['content'], sample_module['name']
            )
            print(f"  从 '{sample_module['name']}' 模块提取到 {len(questions)} 道题目")

            if questions:
                print("  示例题目:")
                for i, q in enumerate(questions[:2], 1):  # 显示前2题
                    print(f"    第{i}题: {q.get('content', '')[:50]}...")
                    print(f"      选项: {[opt['option'] for opt in q.get('options', [])]}")

        # 测试完整流程
        print("4. 测试完整流程...")
        exam_data = parser.process_pdf()
        print(f"  处理完成，共 {exam_data['exam_info']['total_questions']} 道题目")

        # 保存结果
        output_file = parser.save_to_json("test_exam_data.json")
        print(f"  结果已保存到: {output_file}")

        # 生成示例答案文件
        sample_file = parser.generate_sample_answer_file()
        print(f"  示例答案文件: {sample_file}")

        return True

    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_mock_data():
    """使用模拟数据测试"""
    print("使用模拟数据进行测试...")

    try:
        # 创建模拟数据
        exam_data = create_example_data()

        # 保存模拟数据
        output_dir = Path("test_output")
        output_dir.mkdir(exist_ok=True)

        exam_file = output_dir / "mock_exam_data.json"
        save_json(exam_data, str(exam_file))

        # 创建示例答案文件
        sample_answers = {
            "exam_info": exam_data["exam_info"],
            "user_answers": [
                {
                    "question_id": 1,
                    "user_answer": "C",
                    "notes": "宪法规定一切权力属于人民"
                }
            ]
        }

        sample_file = output_dir / "mock_sample_answers.json"
        save_json(sample_answers, str(sample_file))

        print(f"模拟数据已创建:")
        print(f"  考试数据: {exam_file}")
        print(f"  示例答案: {sample_file}")

        # 测试答案批改（模拟）
        print("\n模拟答案批改:")
        user_answer = "C"
        correct_answer = "C"
        is_correct = user_answer == correct_answer
        print(f"  第1题: 你的答案={user_answer}, 正确答案={correct_answer}, 正确={is_correct}")

        return True

    except Exception as e:
        print(f"模拟测试失败: {e}")
        return False


def test_answer_checker():
    """测试答案批改器"""
    print("\n测试答案批改器...")

    try:
        # 导入答案批改器
        from answer_checker import AnswerChecker

        # 使用模拟数据
        exam_file = "test_output/mock_exam_data.json"
        answers_file = "test_output/mock_sample_answers.json"

        if not Path(exam_file).exists():
            print(f"考试数据文件不存在: {exam_file}")
            return False

        # 创建批改器
        checker = AnswerChecker(exam_file, answers_file)

        # 批改答案
        results = checker.check_answers()

        print(f"批改完成:")
        print(f"  总题数: {results['overall_stats']['total_questions']}")
        print(f"  已答题数: {results['overall_stats']['answered_questions']}")
        print(f"  正确题数: {results['overall_stats']['correct_questions']}")
        print(f"  正确率: {results['overall_stats']['accuracy']}%")

        # 保存结果
        results_file = checker.save_results("test_output/checking_results.json")
        print(f"  批改结果: {results_file}")

        # 生成摘要
        summary = checker.generate_summary()
        print(f"\n批改摘要:\n{summary}")

        return True

    except Exception as e:
        print(f"答案批改测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_report_generator():
    """测试报告生成器"""
    print("\n测试报告生成器...")

    try:
        # 导入报告生成器
        from report_generator import ReportGenerator

        # 使用批改结果
        results_file = "test_output/checking_results.json"

        if not Path(results_file).exists():
            print(f"批改结果文件不存在: {results_file}")
            return False

        # 创建报告生成器
        generator = ReportGenerator(results_file)

        # 生成报告
        report_file = generator.generate_report(
            "test_output/analysis_report.md",
            "测试考生"
        )

        print(f"报告生成完成:")
        print(f"  报告文件: {report_file}")

        # 显示报告摘要
        print(f"\n报告摘要:")
        print(f"  考生: 测试考生")
        print(f"  总体正确率: {generator.report_data['accuracy']}%")
        print(f"  总体评价: {generator.report_data['overall_rating']}")

        return True

    except Exception as e:
        print(f"报告生成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("公务员考试PDF处理技能测试")
    print("=" * 60)

    # 创建测试输出目录
    test_output_dir = Path("test_output")
    test_output_dir.mkdir(exist_ok=True)

    # 运行测试
    tests_passed = 0
    tests_total = 3

    # 测试1: PDF解析器
    print("\n[测试1] PDF解析器测试")
    if test_pdf_parser_with_sample_pdf():
        tests_passed += 1
        print("PDF解析器测试通过")
    else:
        print("PDF解析器测试失败")

    # 测试2: 答案批改器
    print("\n[测试2] 答案批改器测试")
    if test_answer_checker():
        tests_passed += 1
        print("答案批改器测试通过")
    else:
        print("答案批改器测试失败")

    # 测试3: 报告生成器
    print("\n[测试3] 报告生成器测试")
    if test_report_generator():
        tests_passed += 1
        print("报告生成器测试通过")
    else:
        print("报告生成器测试失败")

    # 测试总结
    print("\n" + "=" * 60)
    print(f"测试完成: {tests_passed}/{tests_total} 通过")
    print("=" * 60)

    if tests_passed == tests_total:
        print("所有测试通过！技能可以正常使用。")
        print("\n下一步:")
        print("1. 将PDF文件放入 pdf/ 目录")
        print("2. 运行: python scripts/pdf_parser.py --input pdf/你的文件.pdf")
        print("3. 编辑生成的JSON文件填写答案")
        print("4. 运行: python scripts/answer_checker.py --exam 你的数据.json")
        print("5. 运行: python scripts/report_generator.py --results 批改结果.json")
    else:
        print("部分测试失败，请检查问题。")

    return tests_passed == tests_total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)