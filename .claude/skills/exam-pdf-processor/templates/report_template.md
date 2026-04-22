# 公务员考试真题分析报告

**报告生成时间：** {{report_date}}  
**考试名称：** {{exam_title}}  
**考生：** {{student_name}}  

---

## 📊 总体统计

| 项目 | 数值 | 百分比 |
|------|------|--------|
| 总题数 | {{total_questions}} | 100% |
| 已答题数 | {{answered_questions}} | {{answered_percentage}}% |
| 正确题数 | {{correct_questions}} | {{accuracy}}% |
| 总得分 | {{total_score}} / {{max_score}} | {{score_percentage}}% |
| 用时 | {{time_spent}} | - |
| 平均每题用时 | {{avg_time_per_question}} | - |

**总体评价：** {{overall_rating}}

---

## 📈 模块表现分析

| 模块 | 题数 | 正确数 | 正确率 | 得分 | 表现评级 |
|------|------|--------|--------|------|----------|
{% for module in modules %}| {{module.name}} | {{module.question_count}} | {{module.correct_count}} | {{module.accuracy}}% | {{module.score}}/{{module.max_score}} | {{module.rating}} |
{% endfor %}

### 模块表现可视化
```
{% for module in modules %}{{module.name}}: {{module.accuracy_bar}}
{% endfor %}
```

---

## 🎯 知识点掌握情况

### 掌握较好的知识点（正确率 ≥ 80%）
{% for point in strong_knowledge_points %}
- **{{point.name}}** ({{point.accuracy}}%) - {{point.question_count}}题
{% else %}
- 暂无掌握特别好的知识点
{% endfor %}

### 需要加强的知识点（正确率 ≤ 60%）
{% for point in weak_knowledge_points %}
- **{{point.name}}** ({{point.accuracy}}%) - {{point.question_count}}题
  - 相关题目：{{point.related_questions}}
{% else %}
- 暂无特别薄弱的知识点
{% endfor %}

---

## 📝 题目类型分析

| 题目类型 | 题数 | 正确数 | 正确率 | 建议 |
|----------|------|--------|--------|------|
{% for type in question_types %}| {{type.name}} | {{type.question_count}} | {{type.correct_count}} | {{type.accuracy}}% | {{type.suggestion}} |
{% endfor %}

---

## ⏱️ 时间管理分析

### 答题速度分布
- **快速完成**（≤ 30秒）：{{fast_questions_count}}题
- **正常速度**（30-90秒）：{{normal_questions_count}}题  
- **较慢**（≥ 90秒）：{{slow_questions_count}}题

### 耗时最长的题目
{% for question in slowest_questions %}
{{loop.index}}. 第{{question.question_id}}题（{{question.time_spent}}秒）- {{question.module}}
{% endfor %}

---

## ❌ 错题分析

### 高频错误题目
{% for question in wrong_questions %}
#### 第{{question.question_id}}题（{{question.module}}）
**题目：** {{question.content|truncate(100)}}

**你的答案：** {{question.user_answer}} ❌  
**正确答案：** {{question.correct_answer}}

**解析：** {{question.explanation}}

**知识点：** {{question.knowledge_points|join(', ')}}

**建议：** {{question.suggestion}}

---
{% endfor %}

---

## 💡 学习建议

### 1. 重点改进领域
{% for suggestion in improvement_suggestions %}
{{loop.index}}. {{suggestion}}
{% endfor %}

### 2. 学习计划建议
1. **每日练习**：每天花30分钟练习薄弱知识点
2. **错题回顾**：每周复习一次错题集
3. **模拟测试**：每周进行一次完整的模拟考试
4. **知识点梳理**：整理常考知识点，建立知识体系

### 3. 考试技巧
- **时间分配**：{{time_management_tips}}
- **答题策略**：{{answering_strategy}}
- **检查方法**：{{review_method}}

---

## 📋 详细数据

### 各模块详细统计
{% for module in detailed_modules %}
#### {{module.name}}
- 题数：{{module.question_count}}
- 正确数：{{module.correct_count}}
- 正确率：{{module.accuracy}}%
- 平均用时：{{module.avg_time}}秒
- 难度分布：易 {{module.easy_percentage}}% / 中 {{module.medium_percentage}}% / 难 {{module.hard_percentage}}%

**题目列表：**
{% for question in module.questions %}
{{loop.index}}. 第{{question.question_id}}题 - {{question.correct_status}} ({{question.time_spent}}秒)
{% endfor %}

{% endfor %}

---

## 🔄 进步跟踪

### 与上次测试对比
{% if previous_report %}
| 项目 | 本次 | 上次 | 变化 |
|------|------|------|------|
| 总体正确率 | {{current_accuracy}}% | {{previous_accuracy}}% | {{accuracy_change}} |
| 总得分 | {{current_score}} | {{previous_score}} | {{score_change}} |
| 平均用时 | {{current_avg_time}}秒 | {{previous_avg_time}}秒 | {{time_change}} |

**进步情况：** {{progress_summary}}
{% else %}
- 这是第一次测试，暂无对比数据
{% endif %}

---

## 📎 附件

1. **完整答题记录**：[exam_data.json]({{exam_data_file}})
2. **错题集**：[wrong_questions.md]({{wrong_questions_file}})
3. **知识点总结**：[knowledge_summary.md]({{knowledge_summary_file}})

---

## 📞 技术支持

如有问题或需要进一步分析，请联系：
- **技能名称：** exam-pdf-processor
- **版本：** {{skill_version}}
- **生成工具：** Claude Code

---

*报告生成说明：本报告基于AI分析生成，仅供参考。实际学习需结合个人情况和教师指导。*

**祝你学习进步，考试顺利！** 🎓