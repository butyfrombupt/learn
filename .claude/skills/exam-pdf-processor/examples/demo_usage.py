#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技能使用演示脚本
展示如何使用公务员考试PDF处理技能
"""

import os
import sys
from pathlib import Path

# 添加脚本目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))


def demo_complete_workflow():
    """演示完整的工作流程"""
    print("=" * 60)
    print("公务员考试PDF处理技能 - 使用演示")
    print("=" * 60)

    # 1. 准备PDF文件
    pdf_file = Path("../../pdf/927学习资料.pdf")
    if not pdf_file.exists():
        print(f"错误：PDF文件不存在: {pdf_file}")
        print("请将PDF文件放入 pdf/ 目录")
        return False

    print(f"1. 找到PDF文件: {pdf_file.name}")

    # 2. 解析PDF
    print("\n2. 解析PDF文件...")
    try:
        from pdf_parser import PDFExamParser

        # 创建输出目录
        output_dir = Path("demo_output")
        output_dir.mkdir(exist_ok=True)

        # 创建解析器
        parser = PDFExamParser(str(pdf_file), str(output_dir))

        # 解析PDF
        exam_data = parser.process_pdf()

        # 保存数据
        exam_json = parser.save_to_json("exam_data.json")
        print(f"  解析完成，数据已保存到: {exam_json}")
        print(f"  共提取 {exam_data['exam_info']['total_questions']} 道题目")

        # 生成示例答案文件
        sample_file = parser.generate_sample_answer_file()
        print(f"  示例答案文件: {sample_file}")

    except Exception as e:
        print(f"  PDF解析失败: {e}")
        print("  使用模拟数据继续演示...")
        return demo_with_mock_data()

    # 3. 编辑答案（模拟）
    print("\n3. 编辑答案（模拟）...")
    print("  请打开以下文件填写答案:")
    print(f"  - {exam_json} (查看题目)")
    print(f"  - {sample_file} (填写答案)")
    print("  填写示例:")
    print("  {")
    print('    "user_answer": "A",')
    print('    "notes": "我的解题思路..."')
    print("  }")

    # 4. 批改答案（模拟）
    print("\n4. 批改答案...")
    try:
        from answer_checker import AnswerChecker

        # 假设用户已经填写了答案
        # 在实际使用中，用户需要先编辑JSON文件
        checker = AnswerChecker(exam_json, sample_file)
        results = checker.check_answers()

        # 保存批改结果
        results_file = checker.save_results(str(output_dir / "checking_results.json"))
        print(f"  批改完成，结果已保存到: {results_file}")
        print(f"  正确率: {results['overall_stats']['accuracy']}%")

        # 生成摘要
        summary = checker.generate_summary()
        print(f"\n  批改摘要:\n{summary[:500]}...")  # 只显示前500字符

    except Exception as e:
        print(f"  答案批改失败: {e}")
        return False

    # 5. 生成报告
    print("\n5. 生成分析报告...")
    try:
        from report_generator import ReportGenerator

        generator = ReportGenerator(str(output_dir / "checking_results.json"))
        report_file = generator.generate_report(
            str(output_dir / "analysis_report.md"),
            "演示用户"
        )

        print(f"  报告已生成: {report_file}")
        print(f"  总体评价: {generator.report_data['overall_rating']}")

        # 显示报告预览
        print("\n  报告预览:")
        print("  - 总体统计和正确率")
        print("  - 各模块表现分析")
        print("  - 知识点掌握情况")
        print("  - 错题分析和改进建议")

    except Exception as e:
        print(f"  报告生成失败: {e}")
        return False

    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)
    print("\n实际使用步骤:")
    print("1. 准备PDF文件放入 pdf/ 目录")
    print("2. 运行: python scripts/pdf_parser.py --input pdf/你的文件.pdf")
    print("3. 编辑生成的JSON文件填写答案")
    print("4. 运行: python scripts/answer_checker.py --exam 你的数据.json")
    print("5. 运行: python scripts/report_generator.py --results 批改结果.json")

    return True


def demo_with_mock_data():
    """使用模拟数据演示"""
    print("\n使用模拟数据演示...")

    try:
        from utils import create_example_data, save_json

        # 创建输出目录
        output_dir = Path("demo_output")
        output_dir.mkdir(exist_ok=True)

        # 创建模拟数据
        exam_data = create_example_data()
        exam_file = output_dir / "mock_exam_data.json"
        save_json(exam_data, str(exam_file))

        # 创建模拟答案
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

        print(f"  模拟数据已创建:")
        print(f"    - 考试数据: {exam_file}")
        print(f"    - 示例答案: {sample_file}")

        # 演示答案批改
        from answer_checker import AnswerChecker
        checker = AnswerChecker(str(exam_file), str(sample_file))
        results = checker.check_answers()

        results_file = checker.save_results(str(output_dir / "mock_checking_results.json"))
        print(f"  批改结果: {results_file}")
        print(f"  正确率: {results['overall_stats']['accuracy']}%")

        # 演示报告生成
        from report_generator import ReportGenerator
        generator = ReportGenerator(str(output_dir / "mock_checking_results.json"))
        report_file = generator.generate_report(
            str(output_dir / "mock_analysis_report.md"),
            "模拟用户"
        )

        print(f"  分析报告: {report_file}")

        return True

    except Exception as e:
        print(f"模拟演示失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def show_quick_start():
    """显示快速开始指南"""
    print("\n" + "=" * 60)
    print("快速开始指南")
    print("=" * 60)

    print("""
1. 安装依赖:
   pip install pdfplumber pandas jinja2

2. 准备PDF文件:
   将公务员考试PDF文件放入 pdf/ 目录

3. 解析PDF:
   python scripts/pdf_parser.py --input pdf/你的文件.pdf --output 输出目录

4. 填写答案:
   编辑生成的JSON文件，在 user_answer 字段填写答案

5. 批改答案:
   python scripts/answer_checker.py --exam 你的数据.json --answers 你的答案.json

6. 生成报告:
   python scripts/report_generator.py --results 批改结果.json --name 你的姓名

高级功能:
- 使用模板: --template templates/report_template.md
- 批量处理: 可以处理多个PDF文件
- 自定义配置: 修改 scripts/ 中的配置文件
""")


def main():
    """主函数"""
    print("选择演示模式:")
    print("1. 完整工作流程演示（需要PDF文件）")
    print("2. 模拟数据演示")
    print("3. 显示快速开始指南")
    print("4. 退出")

    try:
        choice = input("\n请输入选择 (1-4): ").strip()

        if choice == "1":
            demo_complete_workflow()
        elif choice == "2":
            demo_with_mock_data()
        elif choice == "3":
            show_quick_start()
        elif choice == "4":
            print("退出演示")
        else:
            print("无效选择")

    except KeyboardInterrupt:
        print("\n演示已取消")
    except Exception as e:
        print(f"演示出错: {e}")


if __name__ == "__main__":
    main()