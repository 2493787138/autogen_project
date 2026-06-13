"""FileValidator：审查代码与执行结果，决定 handoff 或终止。"""

from autogen_agentchat.agents import AssistantAgent

from config import get_client
from prompt.load_prompt import load_prompt
from utils import file_tools as tools


def build_validator() -> AssistantAgent:
    """构建校验 Agent：静态审查代码，通过后交给 Executor，最终输出 FILE_DONE。"""
    return AssistantAgent(
        name="FileValidator",
        description="审查代码安全性与正确性，验收执行结果",
        model_client=get_client("qwen-turbo"),
        system_message=load_prompt("file/validator"),
        tools=[tools.read_file],
        handoffs=["FileExecutor", "FileCoder"],
        reflect_on_tool_use=True,
    )
