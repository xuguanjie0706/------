"""
LLM提供层。

集中管理模型初始化，避免在业务代码中散落模型参数。
后续如果要切换到其他供应商（OpenAI/DeepSeek等），
只需改这个模块，不影响上层流程。
"""

from langchain_ollama import ChatOllama


def build_llm(model_name: str) -> ChatOllama:
    """
    构建并返回统一的ChatOllama实例。

    参数说明：
    - model_name: Ollama中已拉取的模型名。

    关键参数：
    - temperature=0: 评审任务追求稳定输出，降低随机性。
    - num_ctx=16384: 提升可处理上下文长度，便于注入路标/样本/正文。
    """
    return ChatOllama(
        model=model_name,
        base_url="http://localhost:11434/v1",
        temperature=0,
        num_ctx=16384,
    )
