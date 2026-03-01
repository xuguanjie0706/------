"""
程序入口。

保持极简：只负责读取配置并启动总流程。
这样做可避免入口文件臃肿，便于后续接入CLI/Web。
"""

from config import CONFIG
from review_pipeline import run_review_pipeline


if __name__ == "__main__":
    run_review_pipeline(CONFIG)
