"""FileReader：读取 workspace 文件并 handoff 给 Coder。"""

from autogen_agentchat.agents import AssistantAgent

from config import get_client
from prompt.load_prompt import load_prompt
from utils import file_tools as tools


def build_reader() -> AssistantAgent:
    """构建入口 Agent：列目录、搜索、读文件，完成后交给 FileCoder。"""
    return AssistantAgent(
        name="FileReader",
        description="读取 workspace 文件并汇总上下文",
        model_client=get_client("qwen-turbo"),
        system_message=load_prompt("file/reader"),
        tools=[tools.list_files, tools.find_files, tools.read_file],
        handoffs=["FileCoder"],
        reflect_on_tool_use=True,
        max_tool_iterations=3,
    )
