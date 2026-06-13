"""FileCoder：纯 LLM 写码 Agent，不调用工具。"""

from autogen_agentchat.agents import AssistantAgent

from config import get_client
from prompt.load_prompt import load_prompt


def build_coder() -> AssistantAgent:
    """构建写码 Agent：根据上下文生成可执行代码块，交给 FileValidator 审查。"""
    return AssistantAgent(
        name="FileCoder",
        description="根据上下文编写 Python 代码",
        model_client=get_client("qwen-turbo"),
        system_message=load_prompt("file/coder"),
        tools=[],
        handoffs=["FileValidator"],
    )
