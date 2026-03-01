"""
领域模型定义层。

这个模块只放“纯数据结构”，不放业务逻辑，方便：
1) 在不同模块之间传递统一对象；
2) 后续迁移到数据库或API层时保持结构稳定；
3) 做单元测试时可独立构造输入输出。
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Skill:
    """
    技能定义（可理解为可调度的“评审工具”）。

    key: 技能唯一标识（用于配置与匹配）
    name: 技能展示名（用于Prompt输出）
    desc: 技能说明（让评审Agent理解检查目标）
    check_points: 检查点列表（细化执行标准）
    """

    key: str
    name: str
    desc: str
    check_points: List[str]


@dataclass
class ReviewerProfile:
    """
    评论员画像。

    role: 角色名（例如“热血玄幻主编”）
    goal: 评审目标（偏好与考核重点）
    backstory: 背景设定（用于强化风格）
    """

    role: str
    goal: str
    backstory: str


@dataclass
class GenreProfile:
    """
    小说类型画像（系统调度核心）。

    一个类型画像决定：
    - 属于男频/女频/通用哪个频道；
    - 调用哪些skills；
    - 使用哪套评论员阵容；
    - 使用哪份点评模板。
    """

    genre: str
    channel: str
    sub_type: str
    skill_keys: List[str]
    reviewer_profiles: List[ReviewerProfile]
    review_template_name: str
    team_style: str


@dataclass
class ReviewContext:
    """
    单章节评审上下文。

    这是“任务编排层”传给“Task构建层”的核心对象，
    保证评审时拿到完整信息：书名、类型、章节文本、路标、技能、训练样本。
    """

    book_name: str
    genre: str
    chapter_file: str
    chapter_content: str
    story_roadmap: str
    selected_skills: List[Skill] = field(default_factory=list)
    training_examples_text: str = ""
