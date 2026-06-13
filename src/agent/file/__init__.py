"""File 子系统：SocietyOfMindAgent 包装内层 Swarm，对外呈现为单一 File Agent。"""

from autogen_agentchat.agents import SocietyOfMindAgent

from agent.file.team import build_file_swarm
from config import get_client
from prompt.load_prompt import load_prompt

# 将内层对话压缩为对外一段结论，供外层 Summary 接力
_RESPONSE_PROMPT = (
    "根据内层团队对话，输出一段面向用户的结构化结论，包含："
    "任务摘要、涉及的文件路径、变更说明、代码执行结果（如有）。"
    "使用简洁中文，不要输出 Final，不要提及内部 Agent 名称或 handoff 过程。"
)


def build_file() -> SocietyOfMindAgent:
    """构建对外 File Agent（内层 Swarm + SocietyOfMind 汇总）。"""
    inner_team = build_file_swarm()

    return SocietyOfMindAgent(
        name="File",
        team=inner_team,
        model_client=get_client("qwen-turbo"),
        description=(
            "文件与代码任务负责人：读文件、写代码、校验、Docker 执行。"
            "涉及 workspace 文件操作或代码运行请选它。"
        ),
        instruction=load_prompt("file/society"),
        response_prompt=_RESPONSE_PROMPT,
    )
