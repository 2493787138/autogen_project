"""内层 File Swarm：Reader → Coder → Validator ↔ Executor。"""

from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.teams import Swarm

from agent.file.coder import build_coder
from agent.file.executor import build_executor
from agent.file.reader import build_reader
from agent.file.validator import build_validator


def build_file_swarm() -> Swarm:
    """
    构建内层 Swarm 团队。

    流转：FileReader → FileCoder → FileValidator → FileExecutor → FileValidator
    Validator 验收通过时输出 FILE_DONE 触发内层终止。
    """
    inner_termination = (
        TextMentionTermination("FILE_DONE")
        | MaxMessageTermination(max_messages=16)
    )

    return Swarm(
        participants=[
            build_reader(),
            build_coder(),
            build_validator(),
            build_executor(),
        ],
        termination_condition=inner_termination,
    )
