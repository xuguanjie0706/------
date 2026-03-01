"""
评审总流程编排模块（Pipeline）。

职责：
- 组装配置、知识库、团队、任务；
- 执行章节级评审；
- 处理多评审聚合；
- 更新史官路标和评审索引。

这个模块是系统主干，其他模块都是它的支撑层。
"""

from crewai import Crew, Process

from config import AppConfig
from knowledge_base import default_profile, get_profile_maps
from llm_provider import build_llm
from models import ReviewContext
from repository import (
    list_target_chapters,
    load_story_roadmap,
    load_training_examples,
    read_chapter,
    save_review_report,
    append_roadmap,
    upsert_summary_json,
)
from review_aggregator import aggregate_reviews
from tasks_builder import build_review_task, build_chronicler_task
from team_factory import create_review_team


def run_review_pipeline(cfg: AppConfig) -> None:
    """
    启动评审流程。

    主流程步骤：
    1) 初始化模型与类型画像；
    2) 装载章节、路标、训练样本；
    3) 执行评论员评审（单评审或多评审）；
    4) 可选做总评聚合；
    5) 史官写入增量路标；
    6) 持久化报告与索引。
    """

    # 1) 初始化LLM
    llm = build_llm(cfg.model_name)

    # 2) 读取“内置 + 外置”类型配置，决定本次调度策略
    profiles_map, templates_map, skills_map = get_profile_maps(cfg.external_genre_config_path)
    profile = profiles_map.get(cfg.genre, default_profile(cfg.genre))

    # 按类型画像的 skill_keys 取出真正可用的技能对象
    selected_skills = [skills_map[k] for k in profile.skill_keys if k in skills_map]

    # 模板名未命中时，回退到通用“番茄爆款潜力评估表”
    template_text = templates_map.get(profile.review_template_name, templates_map["番茄爆款潜力评估表"])

    # 3) 发现本次要处理的章节
    chapters = list_target_chapters(cfg.chapters_dir, cfg.target_chapters)
    if not chapters:
        print(f"[WARN] 未找到可处理章节。目录: {cfg.chapters_dir}")
        return

    # 4) 建队：评论员 + 史官
    reviewers, chronicler = create_review_team(cfg.book_name, profile, llm, verbose=cfg.verbose)

    # 控制启用评论员数量（至少1位）
    active_reviewers = reviewers[: max(1, cfg.review_top_k)]

    # 5) 装载训练样本与史官路标（作为评审上下文）
    training_text = load_training_examples(cfg.training_examples_dir, cfg.genre)
    story_roadmap = load_story_roadmap(cfg.roadmap_path, cfg.book_name, cfg.genre)

    # 6) 逐章评审
    for chapter_file in chapters:
        content = read_chapter(cfg.chapters_dir, chapter_file)

        # 构建单章上下文，供评论员与任务构建器使用
        ctx = ReviewContext(
            book_name=cfg.book_name,
            genre=cfg.genre,
            chapter_file=chapter_file,
            chapter_content=content,
            story_roadmap=story_roadmap,
            selected_skills=selected_skills,
            training_examples_text=training_text,
        )

        print(f"\n[INFO] 评审章节: {chapter_file} | 类型: {cfg.genre} | 团队: {cfg.book_name}")

        # 6.1) 分评审执行（当前为顺序执行，稳定优先；可后续改并行）
        review_results = []
        for reviewer in active_reviewers:
            review_task = build_review_task(reviewer, ctx, profile, template_text)
            review_crew = Crew(agents=[reviewer], tasks=[review_task], process=Process.sequential, verbose=cfg.verbose)
            result = str(review_crew.kickoff())
            review_results.append((reviewer.role, result))

        # 6.2) 总评聚合（多评审开关开启且分评审>1时才执行）
        if cfg.multi_review_enabled and len(review_results) > 1:
            aggregate_text = aggregate_reviews(
                cfg.book_name,
                chapter_file,
                cfg.genre,
                llm,
                review_results,
                verbose=cfg.verbose,
            )

            # 组合“分评审 + 总评”到同一份最终报告，方便一次查看
            merged_report_parts = []
            for role, text in review_results:
                merged_report_parts.append(f"# 分评审报告 - {role}\n\n{text}")
            merged_report_parts.append(f"\n\n# 总评聚合报告\n\n{aggregate_text}")
            final_report = "\n\n---\n\n".join(merged_report_parts)
        else:
            # 单评审模式：直接使用第一位评论员结果
            final_report = review_results[0][1]

        # 6.3) 保存评审报告
        report_path = save_review_report(cfg.feedback_dir, chapter_file, final_report)

        # 6.4) 史官更新路标（基于“最终报告”而非某个分评审）
        chronicler_task = build_chronicler_task(chronicler, chapter_file, content, final_report)
        chronicler_crew = Crew(agents=[chronicler], tasks=[chronicler_task], process=Process.sequential, verbose=cfg.verbose)
        chronicler_increment = str(chronicler_crew.kickoff())

        # 把本章增量写回路标，并将最新路标继续用于下一章
        story_roadmap = append_roadmap(cfg.roadmap_path, story_roadmap, chronicler_increment)

        # 6.5) 写入章节索引，便于后续追踪
        upsert_summary_json(cfg.report_summary_path, cfg.book_name, cfg.genre, chapter_file, report_path)

        print(f"[OK] 已完成: {chapter_file}")
        print(f"      评审报告: {report_path}")
        print(f"      路标更新: {cfg.roadmap_path}")
