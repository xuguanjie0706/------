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
    3) 要求证据化点评，避免空泛评价；
    4) 明确要求引用三层路标标签（已证实/推断/建议）。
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
6) 在“设定冲突告警”中，必须标注冲突对应的路标标签层级：
   - [已证实] / [推断] / [建议]
""",
        expected_output=f"{context.chapter_file} 的结构化评审报告。",
        agent=reviewer,
    )


def build_chronicler_task(chronicler, chapter_file: str, chapter_content: str, review_result: str) -> Task:
    """
    构建“史官增量任务”。

    输入：章节正文 + 最终评审结果
    输出：可直接追加到 story_roadmap 的结构化增量块。

    新规范（三层标签）：
    - [已证实]：正文明确出现，且必须附“证据章号+原句关键词”。
    - [推断]：可由正文合理推导，但尚未明确落地。
    - [建议]：编辑建议，不属于剧情既成事实。
    """
    return Task(
        description=f"""
你是史官系统。请基于章节与评审结果，生成“可增量写入路标”的摘要。

【章节】{chapter_file}
【正文】
{chapter_content[:5000]}

【评审结果】
{review_result[:5000]}

【硬规则（必须遵守）】
1) 路标必须按三层标签输出：
   - [已证实]
   - [推断]
   - [建议]
2) 每条“设定/事件”若归入 [已证实]，必须包含：
   - 证据章号（例如：{chapter_file}）
   - 原句关键词（2-8字，可多个）
3) 若缺少“证据章号+原句关键词”，该条不能进入 [已证实]，只能放入 [推断] 或删除。
4) 严禁把纯编辑建议写进 [已证实]。

输出格式（严格遵守）：
## {chapter_file} 史官增量
### [已证实]
- 事件/设定：...
  - 证据章号：{chapter_file}
  - 原句关键词："..."、"..."

### [推断]
- 事件/设定：...
  - 推断依据：...

### [建议]
- 编辑建议：...
- 编辑建议：...

### [冲突检查]
- 与既有路标冲突：有/无
- 冲突项：...
- 修复建议：...
""",
        expected_output=f"{chapter_file} 的三层标签史官增量记录（含证据约束）。",
        agent=chronicler,
    )
