"""
数据读写模块（Repository层）。

职责边界：
- 只负责文件系统IO，不放业务决策；
- 给上层提供稳定的“读/写/追加”函数；
- 便于未来切到数据库时最小化改动。
"""

import json
import os
import re
import time
from typing import List, Optional


def list_target_chapters(chapters_dir: str, target_numbers: Optional[List[int]] = None) -> List[str]:
    """
    列出目标章节文件。

    规则：
    - 文件名需以 ch 开头、.md 结尾（例如 ch12.md）
    - 自动按章节号排序
    - 若 target_numbers 提供，则只保留指定章节号
    """
    if not os.path.isdir(chapters_dir):
        return []

    files = [f for f in os.listdir(chapters_dir) if f.endswith(".md") and f.startswith("ch")]

    def extract_num(fn: str) -> int:
        nums = re.findall(r"\d+", fn)
        return int(nums[0]) if nums else 10**9

    files.sort(key=extract_num)
    if target_numbers:
        target_set = set(target_numbers)
        files = [f for f in files if extract_num(f) in target_set]
    return files


def load_story_roadmap(path: str, book_name: str, genre: str) -> str:
    """
    读取史官路标。

    若文件不存在，则返回一个初始化模板。
    """
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return (
        f"# {book_name} 全景路标\n"
        f"- 类型：{genre}\n"
        "- 说明：用于记录剧情流水账、角色状态、设定变更。\n\n"
        "## 剧情流水账\n"
    )


def load_training_examples(training_examples_dir: str, genre: str) -> str:
    """
    加载训练样本（用于提升点评风格稳定性）。

    读取顺序：
    1) training_examples/common/*.md
    2) training_examples/{genre}/*.md

    为避免上下文过长，最多读取每个目录前8个样本，
    每个样本截断到1500字符。
    """
    candidate_dirs = [
        os.path.join(training_examples_dir, "common"),
        os.path.join(training_examples_dir, genre),
    ]

    chunks: List[str] = []
    for d in candidate_dirs:
        if not os.path.isdir(d):
            continue
        md_files = sorted([f for f in os.listdir(d) if f.endswith(".md")])
        for fn in md_files[:8]:
            fp = os.path.join(d, fn)
            try:
                with open(fp, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                if content:
                    chunks.append(f"### 样本：{fn}\n{content[:1500]}")
            except Exception:
                # 样本读取失败不影响主流程
                continue

    if not chunks:
        return "（暂无训练样本，按技能准则直接评审）"

    return "\n\n".join(chunks)


def read_chapter(chapters_dir: str, chapter_file: str) -> str:
    """读取单章节正文。"""
    with open(os.path.join(chapters_dir, chapter_file), "r", encoding="utf-8") as f:
        return f.read()


def save_review_report(feedback_dir: str, chapter_file: str, report_text: str) -> str:
    """
    保存评审报告，带时间戳防覆盖。

    返回写入后的报告路径。
    """
    ts = time.strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(feedback_dir, f"{chapter_file.replace('.md', '')}_review_{ts}.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    return out_path


def append_roadmap(roadmap_path: str, base_roadmap: str, chronicler_increment: str) -> str:
    """
    追加史官增量并回写路标文件。

    返回最新路标全文（便于下一章节继续使用最新上下文）。
    """
    merged = base_roadmap.rstrip() + "\n\n" + chronicler_increment.strip() + "\n"
    with open(roadmap_path, "w", encoding="utf-8") as f:
        f.write(merged)
    return merged


def upsert_summary_json(report_summary_path: str, book_name: str, genre: str, chapter_file: str, review_path: str) -> None:
    """
    更新评审索引JSON。

    该文件用于快速查看“哪些章节已经评过、对应哪份报告”。
    """
    payload = {"book_name": book_name, "genre": genre, "updated_at": int(time.time()), "chapters": []}
    if os.path.exists(report_summary_path):
        try:
            with open(report_summary_path, "r", encoding="utf-8") as f:
                payload = json.load(f)
        except Exception:
            # 历史文件损坏时，自动回退到新结构
            pass

    chapters = payload.setdefault("chapters", [])
    chapters.append({"chapter": chapter_file, "report": review_path, "time": int(time.time())})

    with open(report_summary_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
