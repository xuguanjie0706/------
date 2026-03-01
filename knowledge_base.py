"""
知识库模块（Skills / Templates / Genre Profiles）。

这是系统的“策略大脑”：
- SKILLS_LIBRARY：定义可调度能力；
- REVIEW_TEMPLATES：定义输出模板；
- GENRE_PROFILES：定义类型到能力/团队/模板的映射；
- 外置配置加载：支持通过JSON无代码扩展类型。
"""

import json
import os
from typing import Dict, Tuple

from models import Skill, GenreProfile, ReviewerProfile


# =============================
# 1) 技能库：可复用的“评审工具集”
# =============================
SKILLS_LIBRARY: Dict[str, Skill] = {
    "golden_opening": Skill(
        key="golden_opening",
        name="黄金开头审计",
        desc="开篇三段内是否建立冲突/反差/利益点。",
        check_points=["前300字是否有核心冲突", "是否有反套路或高辨识度设定", "是否出现推动继续阅读的悬念"],
    ),
    "hook_retention": Skill(
        key="hook_retention",
        name="钩子留存审计",
        desc="章尾是否具备强留存钩子。",
        check_points=["是否有未解决问题", "是否有角色命运悬念", "是否有新道具/新情报钩子"],
    ),
    "pacing_density": Skill(
        key="pacing_density",
        name="节奏密度审计",
        desc="单位篇幅爆点密度与推进效率。",
        check_points=["场景是否推进剧情", "是否存在冗余描写", "快节奏与可读性是否平衡"],
    ),
    "logic_consistency": Skill(
        key="logic_consistency",
        name="逻辑自洽校验",
        desc="世界观规则、人物行为、前后因果是否一致。",
        check_points=["设定是否冲突", "人物动机是否合理", "战力资源信息差是否合理"],
    ),
    "upgrade_sense": Skill(
        key="upgrade_sense",
        name="升级爽感审计",
        desc="主角是否得到阶段性成长或奖励反馈。",
        check_points=["是否有可量化成长", "爽点是否兑现", "收益是否匹配风险"],
    ),
    "power_system": Skill(
        key="power_system",
        name="战力体系校验",
        desc="等级、招式、资源、克制关系是否可解释。",
        check_points=["越级是否有铺垫", "技能效果是否稳定", "战斗结果是否符合规则"],
    ),
    "villain_iq": Skill(
        key="villain_iq",
        name="反派智商监测",
        desc="反派行为不能为了送人头而降智。",
        check_points=["反派动机自洽", "反派策略合理", "无明显降智"],
    ),
    "emotion_tension": Skill(
        key="emotion_tension",
        name="情绪拉扯审计",
        desc="对话、动作、潜台词是否具备情绪张力。",
        check_points=["核心关系是否推进", "冲突是否有代入", "微表情语气是否有效"],
    ),
    "ritual_etiquette": Skill(
        key="ritual_etiquette",
        name="位分礼仪校验",
        desc="宫廷/权谋礼制细节是否准确不跳戏。",
        check_points=["称呼是否正确", "礼节是否匹配身份", "制度规则是否稳定"],
    ),
    "foreshadowing": Skill(
        key="foreshadowing",
        name="细节伏笔监测",
        desc="是否埋设有效伏笔并可在后文回收。",
        check_points=["是否出现可追踪线索", "伏笔是否自然", "是否避免硬拗回收"],
    ),
}


# =============================
# 2) 模板库：按类型约束输出结构
# =============================
REVIEW_TEMPLATES: Dict[str, str] = {
    "番茄爆款潜力评估表": """
## 【番茄爆款潜力评估表】
| 维度 | 得分 | 权重 | 评价 |
|------|------|------|------|
| **1) 黄金开头** | x/10 | 25% | xxx |
| **2) 情绪拉扯/爽感兑现** | x/10 | 25% | xxx |
| **3) 钩子留存** | x/10 | 20% | xxx |
| **4) 节奏密度** | x/10 | 15% | xxx |
| **5) 逻辑自洽** | x/10 | 15% | xxx |

### 综合评分
- 加权总分：x/10
- 爆款潜力等级：S/A/B/C

### 主编改稿令（必须可执行）
1. xxx
2. xxx
3. xxx

### 章节简介更新（100-150字）
xxx
""".strip(),
    "女频情绪与关系评估表": """
## 【女频情绪与关系评估表】
| 维度 | 得分 | 权重 | 评价 |
|------|------|------|------|
| **1) 情绪拉扯** | x/10 | 30% | xxx |
| **2) 关系推进** | x/10 | 25% | xxx |
| **3) 细节伏笔** | x/10 | 20% | xxx |
| **4) 留存钩子** | x/10 | 15% | xxx |
| **5) 设定礼仪自洽** | x/10 | 10% | xxx |

### 综合结论
- 情绪价值等级：S/A/B/C
- 追更驱动因子：xxx

### 主编改稿令
1. xxx
2. xxx
3. xxx
""".strip(),
    "男频爽感与战力评估表": """
## 【男频爽感与战力评估表】
| 维度 | 得分 | 权重 | 评价 |
|------|------|------|------|
| **1) 升级爽感** | x/10 | 30% | xxx |
| **2) 战力体系自洽** | x/10 | 25% | xxx |
| **3) 打脸与反转张力** | x/10 | 20% | xxx |
| **4) 钩子留存** | x/10 | 15% | xxx |
| **5) 节奏密度** | x/10 | 10% | xxx |

### 综合结论
- 爽点兑现等级：S/A/B/C
- 商业化潜力标签：xxx

### 主编改稿令
1. xxx
2. xxx
3. xxx
""".strip(),
}


# =============================
# 3) 内置类型画像：默认可用策略
# =============================
GENRE_PROFILES: Dict[str, GenreProfile] = {
    "男频玄幻": GenreProfile(
        genre="男频玄幻",
        channel="男频",
        sub_type="玄幻",
        skill_keys=["golden_opening", "upgrade_sense", "power_system", "villain_iq", "hook_retention", "pacing_density", "logic_consistency"],
        reviewer_profiles=[
            ReviewerProfile(role="热血玄幻主编", goal="追求燃、爽、快。", backstory="擅长打脸、逆袭、升级体系调优。"),
            ReviewerProfile(role="战力系统工程师", goal="校验境界、资源、技能机制。", backstory="像审计员一样检查设定闭环。"),
        ],
        review_template_name="男频爽感与战力评估表",
        team_style="强结果导向",
    ),
    "女频宫斗": GenreProfile(
        genre="女频宫斗",
        channel="女频",
        sub_type="宫斗",
        skill_keys=["golden_opening", "emotion_tension", "ritual_etiquette", "foreshadowing", "hook_retention", "pacing_density", "logic_consistency"],
        reviewer_profiles=[
            ReviewerProfile(role="细腻情感主编", goal="追求关系张力与情绪价值。", backstory="擅长宫斗、宅斗关系线调优。"),
            ReviewerProfile(role="礼制设定校验官", goal="校验位分礼仪与权力结构。", backstory="对称谓礼节错误零容忍。"),
        ],
        review_template_name="女频情绪与关系评估表",
        team_style="高情绪价值",
    ),
    "男频都市爽文": GenreProfile(
        genre="男频都市爽文",
        channel="男频",
        sub_type="都市",
        skill_keys=["golden_opening", "upgrade_sense", "villain_iq", "hook_retention", "pacing_density", "logic_consistency"],
        reviewer_profiles=[
            ReviewerProfile(role="都市爽文主编", goal="高频打脸、强冲突、快兑现。", backstory="擅长节奏压缩与爽点抬升。"),
        ],
        review_template_name="番茄爆款潜力评估表",
        team_style="快节奏高爆点",
    ),
}


def default_profile(genre: str) -> GenreProfile:
    """
    当目标类型未命中内置/外置配置时，使用兜底画像。
    """
    return GenreProfile(
        genre=genre,
        channel="通用",
        sub_type="未知",
        skill_keys=["golden_opening", "hook_retention", "pacing_density", "logic_consistency"],
        reviewer_profiles=[ReviewerProfile(role="通用网文主编", goal="优化文本质量与留存。", backstory="跨品类审稿，擅长识别驱动力。")],
        review_template_name="番茄爆款潜力评估表",
        team_style="通用评估",
    )


def _parse_external_profile(genre: str, raw: dict) -> GenreProfile:
    """
    将外置JSON中的类型配置解析为 GenreProfile。

    支持字段缺省，缺省时自动回退默认值，避免配置不完整导致崩溃。
    """
    reviewer_profiles = []
    for rp in raw.get("reviewer_profiles", []):
        reviewer_profiles.append(
            ReviewerProfile(
                role=rp.get("role", "通用评审"),
                goal=rp.get("goal", "优化章节可读性和商业留存"),
                backstory=rp.get("backstory", "你是资深网文评审。"),
            )
        )
    if not reviewer_profiles:
        reviewer_profiles = [ReviewerProfile(role="通用网文主编", goal="优化文本质量与留存。", backstory="跨品类审稿。")]

    return GenreProfile(
        genre=genre,
        channel=raw.get("channel", "通用"),
        sub_type=raw.get("sub_type", "未知"),
        skill_keys=raw.get("skill_keys", ["golden_opening", "hook_retention", "pacing_density", "logic_consistency"]),
        reviewer_profiles=reviewer_profiles,
        review_template_name=raw.get("review_template_name", "番茄爆款潜力评估表"),
        team_style=raw.get("team_style", "通用评估"),
    )


def load_external_genre_profiles(config_path: str) -> Dict[str, GenreProfile]:
    """
    读取外置类型配置。

    文件格式：
    {
      "女频现言": { ...GenreProfile字段... },
      "男频科幻": { ... }
    }

    异常策略：
    - 路径不存在 / JSON非法 / 结构不符合时，返回空字典，不中断主流程。
    """
    if not config_path or not os.path.exists(config_path):
        return {}
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return {}

    if not isinstance(data, dict):
        return {}

    out: Dict[str, GenreProfile] = {}
    for genre, raw in data.items():
        if isinstance(raw, dict):
            out[genre] = _parse_external_profile(genre, raw)
    return out


def get_profile_maps(config_path: str) -> Tuple[Dict[str, GenreProfile], Dict[str, str], Dict[str, Skill]]:
    """
    返回运行时使用的三张映射表：
    - profiles: 类型画像（内置 + 外置覆盖）
    - templates: 点评模板
    - skills: 技能库
    """
    profiles = dict(GENRE_PROFILES)
    external = load_external_genre_profiles(config_path)
    profiles.update(external)  # 外置配置优先
    return profiles, REVIEW_TEMPLATES, SKILLS_LIBRARY
