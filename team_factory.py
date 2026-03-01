"""
团队工厂模块。

职责：
- 根据 GenreProfile 动态创建评论员阵容；
- 固定创建“首席史官”用于设定与时间线一致性维护。

这样做的价值：
- 评论团队和类型配置解耦；
- 你只改类型画像，不用改建队代码。
"""

from typing import List, Tuple

from crewai import Agent

from models import GenreProfile


def create_review_team(book_name: str, profile: GenreProfile, llm, verbose: bool = True) -> Tuple[List[Agent], Agent]:
    """
    按类型画像创建评审团队。

    参数：
    - book_name: 小说名，会作为角色名前缀，形成“以小说为名组队”。
    - profile: 类型画像，决定评论员数量与角色描述。
    - llm: 统一模型实例。
    - verbose: 是否输出详细执行日志。

    返回：
    - reviewers: 评论员列表（可用于单评审或多评审）
    - chronicler: 史官Agent（维护路标）
    """
    config = {
        "llm": llm,
        "verbose": verbose,
        "allow_delegation": False,  # 禁止代理再分派任务，避免流程不可控
    }

    # 1) 动态构建评论员
    reviewers: List[Agent] = []
    for rp in profile.reviewer_profiles:
        reviewers.append(
            Agent(
                role=f"{book_name}·{rp.role}",
                goal=rp.goal,
                backstory=rp.backstory,
                **config,
            )
        )

    # 2) 固定构建史官
    chronicler = Agent(
        role=f"{book_name}·首席史官",
        goal="维护剧情流水账与设定档案，严禁幻觉、严禁张冠李戴。",
        backstory="你负责核对人名、设定、时间线、物品与事件因果，发现冲突必须指出并给出修复建议。",
        **config,
    )

    return reviewers, chronicler
