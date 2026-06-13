"""FileExecutor：无 LLM，在 Docker 中执行代码块并 handoff 回 Validator。"""

import re
from typing import AsyncGenerator, Sequence

from autogen_core import CancellationToken
from autogen_core.code_executor import CodeBlock
from autogen_agentchat.agents import BaseChatAgent
from autogen_agentchat.base import Response
from autogen_agentchat.messages import (
    BaseAgentEvent,
    BaseChatMessage,
    HandoffMessage,
    TextMessage,
)

from utils.code_runner import get_code_executor

# 与 CodeExecutorAgent 默认支持的语言一致
_SUPPORTED_LANGUAGES = ["python", "sh", "bash", "shell", "pwsh", "powershell", "ps1"]
_SUPPORTED_REGEX = "|".join(re.escape(lang) for lang in _SUPPORTED_LANGUAGES)


class DockerExecutorAgent(BaseChatAgent):
    """从消息中提取 markdown 代码块，在 Docker 中执行，结果 handoff 给 FileValidator。"""

    def __init__(self) -> None:
        super().__init__(
            name="FileExecutor",
            description="在 Docker 容器中执行 FileCoder 生成的代码块",
        )
        # 仅从 Coder 的消息中提取代码
        self._sources = {"FileCoder"}

    @property
    def produced_message_types(self) -> Sequence[type[BaseChatMessage]]:
        return (HandoffMessage,)

    def _extract_code_blocks(self, text: str) -> list[CodeBlock]:
        """从 markdown 文本中提取 fenced code blocks。"""
        pattern = re.compile(
            rf"```(?:\s*({_SUPPORTED_REGEX}))\n([\s\S]*?)```",
            re.IGNORECASE,
        )
        blocks: list[CodeBlock] = []
        for language, code in pattern.findall(text):
            blocks.append(CodeBlock(code=code, language=language.strip()))
        return blocks

    def _collect_code_blocks(
        self, messages: Sequence[BaseChatMessage]
    ) -> list[CodeBlock]:
        """从指定来源的消息中收集全部代码块。"""
        blocks: list[CodeBlock] = []
        for msg in messages:
            if msg.source in self._sources and isinstance(msg, TextMessage):
                blocks.extend(self._extract_code_blocks(msg.content))
        return blocks

    def _format_result(self, exit_code: int, output: str) -> str:
        """将执行结果格式化为 Validator 可读的摘要。"""
        if not output.strip():
            return f"脚本已执行，无 stdout 输出。退出码: {exit_code}"
        if exit_code != 0:
            return f"执行失败（退出码 {exit_code}）:\n{output}"
        return output

    async def on_messages(
        self,
        messages: Sequence[BaseChatMessage],
        cancellation_token: CancellationToken,
    ) -> Response:
        code_blocks = self._collect_code_blocks(messages)

        if not code_blocks:
            content = (
                "未找到可执行的 markdown 代码块。"
                "请确保 FileCoder 使用 ```python ... ``` 标准格式输出代码。"
            )
            return Response(
                chat_message=HandoffMessage(
                    content=content,
                    source=self.name,
                    target="FileValidator",
                )
            )

        executor = get_code_executor()
        result = await executor.execute_code_blocks(
            code_blocks, cancellation_token=cancellation_token
        )
        summary = (
            f"代码执行结果（共 {len(code_blocks)} 个代码块）:\n"
            f"{self._format_result(result.exit_code, result.output)}"
        )

        return Response(
            chat_message=HandoffMessage(
                content=summary,
                source=self.name,
                target="FileValidator",
            )
        )

    async def on_messages_stream(
        self,
        messages: Sequence[BaseChatMessage],
        cancellation_token: CancellationToken,
    ) -> AsyncGenerator[BaseAgentEvent | BaseChatMessage | Response, None]:
        response = await self.on_messages(messages, cancellation_token)
        yield response

    async def on_reset(self, cancellation_token: CancellationToken) -> None:
        """Executor 无状态，reset 为空操作。"""


def build_executor() -> DockerExecutorAgent:
    """构建 Docker 代码执行 Agent。"""
    return DockerExecutorAgent()
