"""
多评审聚合模块。

职责：
- 接收多个评论员的分报告；
- 通过“总评主编”Agent做二次归纳；
- 产出统一终审结论（主结论/分歧点/置信度/改稿优先级）。
"""

from typing import List, Tuple

from crewai import Crew, Process, Agent, Task


def _build_aggregator_agent(book_name: str, llm, verbose: bool = False) -> Agent:
    """
    构建总评Agent。

    说明：
    - 角色与普通评论员分离，避免“既当运动员又当裁判”；
    - 专注做结构化取舍与冲突合并。
    """
    return Agent(
        role=f"{book_name}·总评主编",
        goal="汇总多位评审意见，输出主结论、分歧点和置信度。",
        backstory="你擅长在多评审意见中做结构化归纳，保持客观与可执行。",
        llm=llm,
        verbose=verbose,
        allow_delegation=False,
    )


def aggregate_reviews(
    book_name: str,
    chapter_file: str,
    genre: str,
    llm,
    review_results: List[Tuple[str, str]],
    verbose: bool = True,
) -> str:
    """
    聚合多评审结果。

    参数：
    - review_results: [(reviewer_role, review_text), ...]
    - verbose: 是否输出详细日志。

    返回：
    - 聚合后的总评文本（Markdown）。
    """
    aggregator = _build_aggregator_agent(book_name, llm, verbose=verbose)

    # 1) 将各评论员意见拼接成统一输入块
    parts: List[str] = []
    for idx, (role, text) in enumerate(review_results, 1):
        parts.append(f"## 评审意见{idx} - {role}\n{text[:5000]}")

    merged_input = "\n\n".join(parts)

    # 2) 要求总评Agent按固定结构输出，便于后续运营或数据抽取
    task = Task(
        description=f"""
请汇总以下关于《{book_name}》章节 {chapter_file}（类型：{genre}）的多评审意见。

{merged_input}

请严格按结构输出：
## 终审结论
- 主结论：...
- 置信度：高/中/低（并说明原因）

## 关键分歧点
1. 分歧点：...
   - 观点A：...
   - 观点B：...
   - 终审取舍：...

## 一致通过的高优先级改稿项（Top 5）
1. ...
2. ...
3. ...
4. ...
5. ...

## 下一章策略建议
- 必做：...
- 可选增强：...
""",
        expected_output=f"{chapter_file} 的多评审聚合结论。",
        agent=aggregator,
    )

    crew = Crew(agents=[aggregator], tasks=[task], process=Process.sequential, verbose=verbose)
    return str(crew.kickoff())
