import asyncio
import sys

from autogen_agentchat.ui import Console
from groupchat import build_team
from utils.code_runner import start_code_executor, stop_code_executor


def sanitize_text(text: str) -> str:
    # 去掉无法正常编码到 utf-8 的 surrogate 字符
    return text.encode("utf-8", errors="ignore").decode("utf-8")


async def main():
    executor_ready = False
    try:
        await start_code_executor()
        executor_ready = True
    except Exception as e:
        print(
            f"警告：代码执行器启动失败（请确认 Docker 已运行且可访问 docker.sock）：{e}"
        )

    team = build_team()
    print("会话已启动。输入 /exit 退出，输入 /reset 清空上下文。")
    if not executor_ready:
        print("提示：代码执行功能不可用，读文件类任务仍可尝试。")

    try:
        while True:
            try:
                user_input = input("你: ")
            except (EOFError, KeyboardInterrupt):
                print("\n退出会话。")
                break

            if user_input is None:
                continue

            user_input = user_input.strip()

            if not user_input:
                continue

            if user_input.lower() in {"/exit", "exit", "quit", "/quit"}:
                print("退出会话。")
                break

            if user_input.lower() == "/reset":
                await team.reset()
                print("上下文已清空。")
                continue

            user_input = sanitize_text(user_input)

            try:
                await Console(team.run_stream(task=user_input))
            except UnicodeEncodeError as e:
                print(f"输入中包含非法字符，已拒绝发送：{e}")
            except RuntimeError as e:
                if "代码执行器未启动" in str(e):
                    print(f"代码执行失败：{e}")
                else:
                    raise
    finally:
        if executor_ready:
            await stop_code_executor()


if __name__ == "__main__":
    asyncio.run(main())
