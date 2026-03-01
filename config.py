"""
全局配置模块（目录化配置版）。

你的目标：
- 只指定一个“小说评委目录”，例如：/Users/xgj/projects/xxx小说评委
- 这个目录里放配置文件，系统自动读取并运行

目录约定（推荐）：
xxx小说评委/
├── review_config.json          # 主配置（必选，建议）
├── chapters/                   # 章节输入
├── training_examples/          # 训练样本
├── genre_profiles.json         # 外置类型画像（可选）
└── feedbacks/                  # 输出目录（自动创建）
"""

import json
import os
from dataclasses import dataclass
from typing import List, Any, Dict


@dataclass
class AppConfig:
    """应用配置对象（主流程唯一配置入口）。"""

    book_name: str
    genre: str
    model_name: str
    project_dir: str
    chapters_dir: str
    feedback_dir: str
    roadmap_path: str
    report_summary_path: str
    training_examples_dir: str
    target_chapters: List[int]
    external_genre_config_path: str
    multi_review_enabled: bool
    review_top_k: int
    verbose: bool


# ---- 环境变量 ----
os.environ["OPENAI_API_KEY"] = "NA"
os.environ["OTEL_SDK_DISABLED"] = "true"


def _safe_read_json(path: str) -> Dict[str, Any]:
    """安全读取JSON，失败时返回空字典，不中断主流程。"""
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


# ==================================================
# 1) 只需要改这一个变量：你的“小说评委目录”
# ==================================================
# 你可以直接改这里，或通过环境变量 NOVEL_REVIEW_HOME 覆盖。
REVIEW_HOME = os.environ.get("NOVEL_REVIEW_HOME", "/Users/xgj/projects/imperial-concubine")

# 主配置文件路径（放在小说评委目录里）
REVIEW_CONFIG_PATH = os.path.join(REVIEW_HOME, "review_config.json")

# 从目录配置文件读取参数（没有就用默认）
file_cfg = _safe_read_json(REVIEW_CONFIG_PATH)


# ==================================================
# 2) 默认值（当 review_config.json 缺失某字段时使用）
# ==================================================
BOOK_NAME = str(file_cfg.get("book_name", os.path.basename(REVIEW_HOME.rstrip("/")) or "my-novel"))
GENRE = str(file_cfg.get("genre", "女频宫斗"))
MODEL_NAME = str(file_cfg.get("model_name", "qwen3:8b"))
TARGET_CHAPTERS = file_cfg.get("target_chapters", [11, 12, 13])

MULTI_REVIEW_ENABLED = bool(file_cfg.get("multi_review_enabled", True))
REVIEW_TOP_K = int(file_cfg.get("review_top_k", 2))

# 日志详细输出开关：
# True  -> 打印详细执行过程，便于调试
# False -> 精简日志，减少终端噪音并略微提速
VERBOSE = bool(file_cfg.get("verbose", True))


# ==================================================
# 3) 目录规则（都落在 REVIEW_HOME 下）
# ==================================================
PROJECT_DIR = REVIEW_HOME
CHAPTERS_DIR = os.path.join(PROJECT_DIR, str(file_cfg.get("chapters_dir", "chapters")))
FEEDBACK_DIR = os.path.join(PROJECT_DIR, str(file_cfg.get("feedback_dir", "feedbacks")))
TRAINING_EXAMPLES_DIR = os.path.join(PROJECT_DIR, str(file_cfg.get("training_examples_dir", "training_examples")))

ROADMAP_PATH = os.path.join(FEEDBACK_DIR, str(file_cfg.get("roadmap_file", "story_roadmap.md")))
REPORT_SUMMARY_PATH = os.path.join(FEEDBACK_DIR, str(file_cfg.get("report_summary_file", "review_summary.json")))

# 外置类型画像文件（默认在同目录下）
EXTERNAL_GENRE_CONFIG_PATH = os.path.join(PROJECT_DIR, str(file_cfg.get("genre_profiles_file", "genre_profiles.json")))


# 运行前确保必要目录存在
os.makedirs(FEEDBACK_DIR, exist_ok=True)
os.makedirs(TRAINING_EXAMPLES_DIR, exist_ok=True)


CONFIG = AppConfig(
    book_name=BOOK_NAME,
    genre=GENRE,
    model_name=MODEL_NAME,
    project_dir=PROJECT_DIR,
    chapters_dir=CHAPTERS_DIR,
    feedback_dir=FEEDBACK_DIR,
    roadmap_path=ROADMAP_PATH,
    report_summary_path=REPORT_SUMMARY_PATH,
    training_examples_dir=TRAINING_EXAMPLES_DIR,
    target_chapters=TARGET_CHAPTERS if isinstance(TARGET_CHAPTERS, list) else [11, 12, 13],
    external_genre_config_path=EXTERNAL_GENRE_CONFIG_PATH,
    multi_review_enabled=MULTI_REVIEW_ENABLED,
    review_top_k=REVIEW_TOP_K,
    verbose=VERBOSE,
)
