"""
任务构建模块。

职责：
- 把结构化上下文（ReviewContext）翻译成可执行的CrewAI Task。
- 统一管理 Prompt 结构，避免散落在流程代码中。
"""

from crewai import Task

from models import ReviewContext, GenreProfile, Skill


def build_skills_text(skills: list[Skill]) -> str:
    """
    将技能对象列表转为可读文本，供评审任务注入。

    输出格式示例：
    1. 【黄金开头审计】开篇三段内是否建立冲突...
       - 前300字是否有核心冲突
       - ...
    """
    lines: list[str] = []
    for idx, s in enumerate(skills, 1):
        lines.append(f"{idx}. 【{s.name}】{s.desc}")
        for cp in s.check_points:
            lines.append(f"   - {cp}")
    return "\n".join(lines)


def build_review_task(reviewer, context: ReviewContext, profile: GenreProfile, template_text: str) -> Task:
    """
    构建“章节评审任务”。

    设计重点：
    1) 强制注入类型、技能、路标、训练样本、正文，减少幻觉；
    2) 强制模板输出，确保结构可复用、可比较；
    3) 要求证据化点评，避免空泛评价。
    """
    skills_text = build_skills_text(context.selected_skills)
    return Task(
        description=f"""
你正在评审《{context.book_name}》的章节：{context.chapter_file}

【小说类型】
- 频道：{profile.channel}
- 细分类：{profile.sub_type}
- 团队风格：{profile.team_style}

【技能调用清单】
{skills_text}

【史官路标（严格对照，防止幻觉）】
{context.story_roadmap[:5000]}

【训练样本（风格参考，不可照抄）】
{context.training_examples_text[:5000]}

【本章正文】
{context.chapter_content[:8000]}

【输出要求】
1) 必须使用以下模版结构输出：
{template_text}
2) 每个维度至少引用1处正文事实。
3) 如发现与路标冲突，增加“## 设定冲突告警”。
4) 增加“## 下一章建议钩子（3条）”。
5) 语言简洁、可执行、面向商业化连载。
""",
        expected_output=f"{context.chapter_file} 的结构化评审报告。",
        agent=reviewer,
    )


def build_chronicler_task(chronicler, chapter_file: str, chapter_content: str, review_result: str) -> Task:
    """
    构建“史官增量任务”。

    输入：章节正文 + 最终评审结果
    输出：可直接追加到 story_roadmap 的结构化增量块。
    """
    return Task(
        description=f"""
你是史官系统。请基于章节与评审结果，生成“可增量写入路标”的摘要。

【章节】{chapter_file}
【正文】
{chapter_content[:5000]}

【评审结果】
{review_result[:5000]}

输出格式：
## {chapter_file} 史官增量
- 关键事件：...
- 角色状态变化：...
- 新增设定/道具：...
- 悬念与待回收伏笔：...
- 与既有设定冲突：...
""",
        expected_output=f"{chapter_file} 的史官增量记录。",
        agent=chronicler,
    )
