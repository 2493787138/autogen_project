"""Docker 代码执行器生命周期管理。"""

from pathlib import Path
from typing import TYPE_CHECKING

from config import WORKSPACE_DIR

if TYPE_CHECKING:
    from autogen_ext.code_executors.docker import DockerCommandLineCodeExecutor

# 全局单例，由 runner.py 在启动时创建、退出时销毁
_executor: "DockerCommandLineCodeExecutor | None" = None


async def start_code_executor() -> None:
    """启动 Docker 代码执行器，工作目录指向 WORKSPACE_DIR。"""
    global _executor
    if _executor is not None:
        return

    from autogen_ext.code_executors.docker import DockerCommandLineCodeExecutor

    work_dir = Path(WORKSPACE_DIR)
    work_dir.mkdir(parents=True, exist_ok=True)

    _executor = DockerCommandLineCodeExecutor(work_dir=work_dir)
    await _executor.start()


async def stop_code_executor() -> None:
    """停止并释放 Docker 代码执行器。"""
    global _executor
    if _executor is not None:
        await _executor.stop()
        _executor = None


def get_code_executor() -> "DockerCommandLineCodeExecutor":
    """获取已启动的代码执行器实例。"""
    if _executor is None:
        raise RuntimeError(
            "代码执行器未启动。请确保 runner 已调用 start_code_executor()，"
            "且 Docker 服务可用。"
        )
    return _executor
